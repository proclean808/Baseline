package one.platformula.droidtap;

import android.nfc.cardemulation.HostApduService;
import android.os.Bundle;
import java.net.NetworkInterface;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.Collections;

public final class TapCardService extends HostApduService {
    private static final byte[] SELECT = hex("00A4040007F0010203040506");
    private static byte[] hex(String s) {
        byte[] out = new byte[s.length() / 2];
        for (int i = 0; i < out.length; i++) out[i] = (byte) Integer.parseInt(s.substring(i*2, i*2+2), 16);
        return out;
    }
    @Override public byte[] processCommandApdu(byte[] apdu, Bundle extras) {
        if (!Arrays.equals(apdu, SELECT)) return hex("6A82");
        try {
            String token = getSharedPreferences("session", MODE_PRIVATE).getString("token", "");
            if (token == null || !token.matches("[0-9a-f]{64}")) return hex("6A82");
            for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!n.isUp() || n.isLoopback()) continue;
                if (!n.getName().startsWith("wlan")) continue;
                for (InetAddress a : Collections.list(n.getInetAddresses())) {
                    if (a.isLoopbackAddress() || a.isLinkLocalAddress() || a.getAddress().length != 4) continue;
                    byte[] address = (a.getHostAddress() + ":18423|" + token).getBytes(StandardCharsets.US_ASCII);
                    byte[] response = Arrays.copyOf(address, address.length + 2);
                    response[response.length - 2] = (byte) 0x90;
                    response[response.length - 1] = 0;
                    return response;
                }
            }
        } catch (Exception ignored) { }
        return hex("6A82");
    }
    @Override public void onDeactivated(int reason) { }
}
