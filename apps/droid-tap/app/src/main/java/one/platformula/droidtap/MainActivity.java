package one.platformula.droidtap;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.AudioTrack;
import android.media.MediaRecorder;
import android.media.ToneGenerator;
import android.media.AudioManager;
import android.nfc.NfcAdapter;
import android.nfc.Tag;
import android.nfc.tech.IsoDep;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.security.SecureRandom;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicBoolean;

public final class MainActivity extends Activity implements NfcAdapter.ReaderCallback {
    private static final int PORT = 18423;
    private static final int RATE = 16000;
    private static final byte[] SELECT = hex("00A4040007F0010203040506");
    private final AtomicBoolean running = new AtomicBoolean(false);
    private NfcAdapter nfc;
    private TextView status;
    private DatagramSocket socket;
    private AudioRecord recorder;
    private AudioTrack player;
    private boolean reader;
    private InetAddress authorizedAddress;
    private int authorizedPort;

    private static byte[] hex(String s) {
        byte[] out = new byte[s.length()/2];
        for (int i = 0; i < out.length; i++) out[i] = (byte) Integer.parseInt(s.substring(i*2,i*2+2),16);
        return out;
    }
    private static String toHex(byte[] input) {
        StringBuilder out = new StringBuilder(input.length * 2);
        for (byte b : input) out.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
        return out.toString();
    }
    private static String sessionId(String keyHex, String nonce) throws Exception {
        return toHex(MessageDigest.getInstance("SHA-256").digest((keyHex + ":" + nonce).getBytes(StandardCharsets.US_ASCII))).substring(0, 16);
    }
    private static String proof(String keyHex, String message) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(hex(keyHex), "HmacSHA256"));
        return toHex(mac.doFinal(message.getBytes(StandardCharsets.US_ASCII)));
    }
    private void say(String s) { runOnUiThread(() -> status.setText(s)); }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        nfc = NfcAdapter.getDefaultAdapter(this);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(24, 48, 24, 24);
        status = new TextView(this);
        status.setText("0TapDance: same Wi-Fi, NFC on, both screens unlocked");
        box.addView(status);
        add(box, "S25: Start speaker", v -> { getSharedPreferences("session", MODE_PRIVATE).edit().putString("role", "s25").apply(); startSpeaker(); });
        add(box, "S26: Arm microphone + NFC tap", v -> { getSharedPreferences("session", MODE_PRIVATE).edit().putString("role", "s26").apply(); armReader(); });
        add(box, "Stop", v -> { getSharedPreferences("session", MODE_PRIVATE).edit().remove("role").apply(); if (reader && nfc != null) { nfc.disableReaderMode(this); reader = false; } stop(); say("Stopped"); });
        setContentView(box);
    }
    private void add(LinearLayout box, String label, View.OnClickListener action) {
        Button button = new Button(this);
        button.setText(label);
        button.setOnClickListener(action);
        box.addView(button);
    }
    private void armReader() {
        if (nfc == null || !nfc.isEnabled()) { say("NFC unavailable or off"); return; }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 71);
            return;
        }
        reader = true;
        nfc.enableReaderMode(this, this, NfcAdapter.FLAG_READER_NFC_A | NfcAdapter.FLAG_READER_SKIP_NDEF_CHECK, null);
        say("Armed: touch the backs, near each NFC antenna");
    }
    @Override public void onRequestPermissionsResult(int request, String[] permissions, int[] grants) {
        super.onRequestPermissionsResult(request, permissions, grants);
        if (request == 71 && grants.length > 0 && grants[0] == PackageManager.PERMISSION_GRANTED) armReader();
    }
    @Override public void onTagDiscovered(Tag tag) {
        try {
            IsoDep iso = IsoDep.get(tag);
            if (iso == null) { say("Other NFC tag; waiting for S25"); return; }
            iso.connect();
            byte[] response = iso.transceive(SELECT);
            iso.close();
            if (response.length < 9 || response[response.length-2] != (byte)0x90 || response[response.length-1] != 0) {
                say("NFC endpoint missing"); return;
            }
            String endpoint = new String(response, 0, response.length-2, StandardCharsets.US_ASCII);
            String[] parts = endpoint.split("\\|", -1);
            String[] pair = parts[0].split(":");
            if (parts.length != 2 || !parts[1].matches("[0-9a-f]{64}") || pair.length != 2 || !pair[0].matches("[0-9.]+") || Integer.parseInt(pair[1]) != PORT) {
                say("Invalid endpoint"); return;
            }
            ToneGenerator tone = new ToneGenerator(AudioManager.STREAM_MUSIC, 75);
            tone.startTone(ToneGenerator.TONE_PROP_BEEP, 170);
            new android.os.Handler(getMainLooper()).postDelayed(tone::release, 300);
            say("Bloop. Connecting to " + pair[0] + ":" + PORT);
            startMic(InetAddress.getByName(pair[0]), parts[1]);
        } catch (Exception ex) { say("Tap failed: " + ex.getClass().getSimpleName()); }
    }
    private void startSpeaker() {
        stop();
        byte[] code = new byte[32];
        new SecureRandom().nextBytes(code);
        if (!getSharedPreferences("session", MODE_PRIVATE).edit().putString("token", toHex(code)).commit()) {
            say("Pairing token unavailable"); return;
        }
        running.set(true);
        new Thread(() -> {
            try {
                socket = new DatagramSocket(PORT);
                socket.setSoTimeout(1000);
                int minimum = AudioTrack.getMinBufferSize(RATE, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT);
                player = new AudioTrack.Builder()
                    .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(RATE).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setBufferSizeInBytes(Math.max(minimum, 3200)).setTransferMode(AudioTrack.MODE_STREAM).build();
                player.play();
                say("S25 speaker listening on UDP " + PORT);
                byte[] bytes = new byte[2048];
                while (running.get()) {
                    DatagramPacket packet = new DatagramPacket(bytes, bytes.length);
                    try {
                        socket.receive(packet);
                        String text = new String(packet.getData(), packet.getOffset(), packet.getLength(), StandardCharsets.US_ASCII);
                        if (text.startsWith("HELLO:")) {
                            String[] hello = text.split(":", -1);
                            String token = getSharedPreferences("session", MODE_PRIVATE).getString("token", "");
                            if (hello.length != 3 || !hello[1].matches("[0-9a-f]{64}") || token == null || !token.matches("[0-9a-f]{64}") || !proof(token, hello[1] + ":S26").equals(hello[2])) continue;
                            authorizedAddress = packet.getAddress();
                            authorizedPort = packet.getPort();
                            byte[] ack = ("READY:" + proof(token, hello[1] + ":S25")).getBytes(StandardCharsets.US_ASCII);
                            socket.send(new DatagramPacket(ack, ack.length, authorizedAddress, authorizedPort));
                            say("Paired #" + sessionId(token, hello[1]) + ": S26 connected; speaker active");
                        } else if (packet.getLength() > 0 && packet.getAddress().equals(authorizedAddress) && packet.getPort() == authorizedPort) {
                            player.write(packet.getData(), packet.getOffset(), packet.getLength());
                        }
                    } catch (java.net.SocketTimeoutException ignored) { }
                }
            } catch (Exception ex) { say("Speaker failed: " + ex.getClass().getSimpleName()); }
            finally { stop(); }
        }, "droid-tap-speaker").start();
    }
    private void startMic(InetAddress target, String token) {
        if (running.get()) return;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            say("Microphone permission missing"); return;
        }
        running.set(true);
        new Thread(() -> {
            try {
                socket = new DatagramSocket();
                byte[] challenge = new byte[32];
                new SecureRandom().nextBytes(challenge);
                String nonce = toHex(challenge);
                byte[] hello = ("HELLO:" + nonce + ":" + proof(token, nonce + ":S26")).getBytes(StandardCharsets.US_ASCII);
                socket.send(new DatagramPacket(hello, hello.length, target, PORT));
                socket.setSoTimeout(1500);
                byte[] ack = new byte[128];
                DatagramPacket reply = new DatagramPacket(ack, ack.length);
                socket.receive(reply);
                if (!reply.getAddress().equals(target) || !new String(ack, 0, reply.getLength(), StandardCharsets.US_ASCII).equals("READY:" + proof(token, nonce + ":S25")))
                    throw new IllegalStateException("peer did not confirm");
                socket.setSoTimeout(0);
                int minimum = AudioRecord.getMinBufferSize(RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
                recorder = new AudioRecord(MediaRecorder.AudioSource.VOICE_COMMUNICATION, RATE,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(minimum, 3200));
                if (recorder.getState() != AudioRecord.STATE_INITIALIZED) throw new IllegalStateException("mic init");
                recorder.startRecording();
                say("Paired #" + sessionId(token, nonce) + ": S26 microphone streaming to S25");
                byte[] bytes = new byte[640];
                while (running.get()) {
                    int n = recorder.read(bytes, 0, bytes.length);
                    if (n > 0) socket.send(new DatagramPacket(bytes, n, target, PORT));
                }
            } catch (Exception ex) { say("Microphone failed: " + ex.getClass().getSimpleName()); }
            finally { stop(); }
        }, "droid-tap-microphone").start();
    }
    private void stop() {
        running.set(false);
        getSharedPreferences("session", MODE_PRIVATE).edit().remove("token").apply();
        authorizedAddress = null;
        authorizedPort = 0;
        if (socket != null) { socket.close(); socket = null; }
        if (recorder != null) { try { recorder.stop(); } catch (Exception ignored) {} recorder.release(); recorder = null; }
        if (player != null) { try { player.stop(); } catch (Exception ignored) {} player.release(); player = null; }
    }
    @Override protected void onResume() {
        super.onResume();
        String role = getSharedPreferences("session", MODE_PRIVATE).getString("role", "");
        if ("s25".equals(role) && !running.get()) startSpeaker();
        if ("s26".equals(role) && !reader) armReader();
    }
    @Override protected void onPause() {
        super.onPause();
        if (reader && nfc != null) { nfc.disableReaderMode(this); reader = false; }
        stop();
    }
    @Override protected void onDestroy() { stop(); super.onDestroy(); }
}
