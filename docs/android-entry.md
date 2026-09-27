# Android entry: S26 operator and S25 keeper

Run from a Baseline checkout on each phone. This is a phone runtime entry point, not an Android screen unlock. Private sensor snapshots remain at `~/.local/share/baseline/snapshot.json` on the phone; `private/` is Git ignored. The script loads the complete project context and council entry rules to stdout.

## One-time preparation on each phone

1. Install Termux, its matching Termux:API add-on, and Termux:Boot from the **same compatible distribution source**. Open Termux:Boot once so Android permits boot execution. Grant the relevant permissions to Termux:API. See the [Termux:Boot instructions](https://github.com/termux/termux-boot#how-to-use).
2. In Termux, run `pkg install python termux-api git`. Do not run `pip install pip`.
3. Clone this private repository with your existing authenticated Git credentials, or update an existing Baseline checkout. The scripts are available in the `codex/threadlocker-export-import` branch until PR #7 is merged.
4. Run on the S26: `bash scripts/phone-entry.sh s26 --speak`. Run on the S25: `bash scripts/phone-entry.sh s25 --speak`. To capture a one-time network location sample, add `--location` after granting location access.

The script acquires a Termux wake lock, reads battery and Wi-Fi connection data when the APIs respond, optionally samples location, writes a restricted local JSON snapshot, and uses speech and a notification if available. Missing API commands are reported, never represented as successful sensor readings. A wake lock keeps the CPU running; it does not turn on the screen or bypass the lock screen.

## Boot entry

After the manual run succeeds, create `~/.termux/boot/start-baseline` on **each** phone with a shebang of `#!/data/data/com.termux/files/usr/bin/bash` and one line pointing to its checkout, for example `bash "$HOME/Baseline/scripts/phone-entry.sh" s26 > "$HOME/.local/share/baseline/boot.log" 2>&1` on the S26, replacing `s26` with `s25` on the S25. Run `chmod 700 ~/.termux/boot/start-baseline`. Termux:Boot executes scripts from that directory after device boot; Samsung background restrictions may still require checking the result. Do not put an endless location polling loop in the boot script.

## Context triggers beyond boot

| Trigger | Grounded implementation |
| --- | --- |
| Location zones | Home Assistant Companion's Location Zone sensor registers Android geofences and emits `android.zone_entered` / `android.zone_exited` events. Route those to a bounded command, with the zone identifier recorded in the event. [Location docs](https://companion.home-assistant.io/docs/core/location/) · [Event docs](https://companion.home-assistant.io/docs/integrations/app-events/) |
| NFC tag | A companion Android app handles NFC tag dispatch and launches the bounded entry action when the device is in an allowed state. [Android NFC guide](https://developer.android.com/develop/connectivity/nfc/nfc) |
| Wi-Fi | Read the current connection with Termux:API. Ordinary apps targeting Android 10+ cannot directly toggle Wi-Fi using `WifiManager.setWifiEnabled`; use an Android settings panel or a deliberately privileged device-owner/Shizuku flow with separate verification. [Android API](https://developer.android.com/reference/android/net/wifi/WifiManager#setWifiEnabled(boolean)) |
| Remote wake | A phone-side reachable service and paired transport must be running. This entry script does not create a peer socket, wake a powered-off phone, or unlock the screen. |

Status: code committed to PR #7 and validated with local shell syntax/smoke checks. Live S26/S25 sensor and boot behavior remain unverified until run on those devices.
