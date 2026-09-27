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

    private static byte[] hex(String s) {
        byte[] out = new byte[s.length()/2];
        for (int i = 0; i < out.length; i++) out[i] = (byte) Integer.parseInt(s.substring(i*2,i*2+2),16);
        return out;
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
        add(box, "S25: Start speaker", v -> startSpeaker());
        add(box, "S26: Arm microphone + NFC tap", v -> armReader());
        add(box, "Stop", v -> stop());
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
            String[] pair = endpoint.split(":");
            if (pair.length != 2 || !pair[0].matches("[0-9.]+") || Integer.parseInt(pair[1]) != PORT) {
                say("Invalid endpoint"); return;
            }
            ToneGenerator tone = new ToneGenerator(AudioManager.STREAM_MUSIC, 75);
            tone.startTone(ToneGenerator.TONE_PROP_BEEP, 170);
            new android.os.Handler(getMainLooper()).postDelayed(tone::release, 300);
            say("Bloop. Connecting to " + endpoint);
            startMic(InetAddress.getByName(pair[0]));
        } catch (Exception ex) { say("Tap failed: " + ex.getClass().getSimpleName()); }
    }
    private void startSpeaker() {
        stop();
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
                        if (packet.getLength() == 5 && new String(packet.getData(), packet.getOffset(), 5, StandardCharsets.US_ASCII).equals("HELLO")) {
                            byte[] ack = "READY".getBytes(StandardCharsets.US_ASCII);
                            socket.send(new DatagramPacket(ack, ack.length, packet.getAddress(), packet.getPort()));
                            say("Bloop. S26 connected; speaker active");
                        } else if (packet.getLength() > 0) player.write(packet.getData(), packet.getOffset(), packet.getLength());
                    } catch (java.net.SocketTimeoutException ignored) { }
                }
            } catch (Exception ex) { say("Speaker failed: " + ex.getClass().getSimpleName()); }
            finally { stop(); }
        }, "droid-tap-speaker").start();
    }
    private void startMic(InetAddress target) {
        if (running.get()) return;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            say("Microphone permission missing"); return;
        }
        running.set(true);
        new Thread(() -> {
            try {
                socket = new DatagramSocket();
                byte[] hello = "HELLO".getBytes(StandardCharsets.US_ASCII);
                socket.send(new DatagramPacket(hello, hello.length, target, PORT));
                socket.setSoTimeout(1500);
                byte[] ack = new byte[16];
                DatagramPacket reply = new DatagramPacket(ack, ack.length);
                socket.receive(reply);
                if (!reply.getAddress().equals(target) || !new String(ack, 0, reply.getLength(), StandardCharsets.US_ASCII).equals("READY"))
                    throw new IllegalStateException("peer did not confirm");
                socket.setSoTimeout(0);
                int minimum = AudioRecord.getMinBufferSize(RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
                recorder = new AudioRecord(MediaRecorder.AudioSource.VOICE_COMMUNICATION, RATE,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(minimum, 3200));
                if (recorder.getState() != AudioRecord.STATE_INITIALIZED) throw new IllegalStateException("mic init");
                recorder.startRecording();
                say("S26 microphone streaming to S25");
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
        if (socket != null) { socket.close(); socket = null; }
        if (recorder != null) { try { recorder.stop(); } catch (Exception ignored) {} recorder.release(); recorder = null; }
        if (player != null) { try { player.stop(); } catch (Exception ignored) {} player.release(); player = null; }
    }
    @Override protected void onPause() {
        super.onPause();
        if (reader && nfc != null) { nfc.disableReaderMode(this); reader = false; }
        stop();
    }
    @Override protected void onDestroy() { stop(); super.onDestroy(); }
}
