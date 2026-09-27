# 0TapDance: back-to-back NFC pairing and one-way live audio

Status: **source prototype, not a tested APK**. Source is in `apps/droid-tap`. Android Gradle Plugin **8.9.0** is pinned (Android's documented Gradle pairing is 8.11.1). This workspace does not include Android SDK, Gradle, or either phone, so no build or physical tap has been verified. [AGP compatibility](https://developer.android.com/build/releases/agp-8-9-0-release-notes).

## The motion

1. Both phones connect to the same Wi-Fi or the same phone hotspot. Both screens remain on and unlocked, NFC enabled.
2. Install the same debug APK on both. On **S25**, open 0TapDance and press **S25: Start speaker** once to save its role. On later launches it starts listening automatically while the app is foreground. It listens locally on UDP port `18423` and emulates an NFC card containing its current Wi-Fi IPv4 address.
3. On **S26**, open 0TapDance and press **S26: Arm microphone + NFC tap** once to save its role. Grant microphone permission. On later launches it arms NFC automatically while the app is foreground.
4. Touch the **backs near the NFC antennas**. On the S25 series, Samsung locates the antenna beside the camera block toward the upper back; align the antenna areas, not the camera lenses. [Samsung placement guide](https://www.samsung.com/ru/support/mobile-devices/where-nfc-on-galaxy-s25-series/). Check the S26 placement in its NFC settings guide. S26 reads S25's address and a fresh 256-bit pairing code from the emulated card, sounds a short bloop, sends a challenge authenticated with that code, and requires S25's authenticated `READY` reply. S26 then streams 16 kHz mono PCM from its mic to the S25 speaker.
5. Tap **Stop** on either phone to clear its saved role. The microphone and speaker stop when their respective activities leave the foreground.

The physical tap is the trigger, local endpoint exchange, and short-lived code handoff. The code is generated when S25 starts listening and discarded on Stop. NFC is not the audio carrier. The spoken word `location` can refer to a geofence or to a network address; this prototype exchanges the **network address**. Geographic location is a separate opted-in sensor in `scripts/phone-entry.sh`.

## Build and test gate

Open `apps/droid-tap` in Android Studio with an Android 35 SDK, JDK 17, and compatible Gradle 8.11.1 installation; build the debug APK and install it on both phones. The project has no checked-in Gradle wrapper binaries, so use your verified local Gradle installation. Test in this order: both screens open → S25 listener → S26 NFC detection → both screens show the same `Paired #` receipt → speak near S26 → audio on S25 → Stop. Check device logs if the NFC field fails to select the service or the UDP reply times out. Other Wi-Fi interfaces, VPN routing, Samsung NFC behavior, and background policies require physical verification.

## Limits and next iteration

- This first prototype is local-only, one-way, unencrypted PCM. The NFC pairing code authenticates the UDP handshake but does not encrypt or authenticate later audio frames. Use it only on a network you control. Add session binding, authenticated encryption, replay defense, and explicit pairing receipts before production or internet use.
- The phones must already share a reachable Wi-Fi network. NFC does not enable Wi-Fi or automatically create Wi-Fi Direct in this version. Wi-Fi Direct or Wi-Fi Aware discovery belongs in the next Android adapter. [Wi-Fi Direct guide](https://developer.android.com/develop/connectivity/wifi/wifi-direct).
- It does not wake a powered-off or locked phone. HCE is set to require unlock and the foreground reader/activity is deliberate. [HCE guide](https://developer.android.com/develop/connectivity/nfc/hce).
- Background microphone startup is restricted on current Android. Foreground capture is required here. [Android microphone service rules](https://developer.android.com/develop/background-work/services/fgs/service-types).
