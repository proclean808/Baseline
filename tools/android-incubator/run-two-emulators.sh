#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence/android-host
test -r /dev/kvm
export ANDROID_AVD_HOME="$RUNNER_TEMP/pf-avds"
mkdir -p "$ANDROID_AVD_HOME"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
sdkmanager "platform-tools" "emulator" "system-images;android-35;google_apis;x86_64" > evidence/android-host/sdk.log 2>&1
for entry in "alpha:5554" "beta:5556"; do
  name="${entry%:*}"
  port="${entry#*:}"
  printf 'no\n' | avdmanager create avd --force --name "$name" --path "$ANDROID_AVD_HOME/$name.avd" --package "system-images;android-35;google_apis;x86_64"
  printf 'avd.ini.encoding=UTF-8\npath=%s\ntarget=android-35\n' "$ANDROID_AVD_HOME/$name.avd" > "$ANDROID_AVD_HOME/$name.ini"
  test -s "$ANDROID_AVD_HOME/$name.avd/config.ini"
  emulator -avd "$name" -port "$port" -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu swiftshader_indirect -memory 1536 > "evidence/android-host/$name-emulator.log" 2>&1 &
done
python3 - <<'PY'
import subprocess,time
for serial in ("emulator-5554","emulator-5556"):
    deadline=time.monotonic()+420
    while time.monotonic()<deadline:
        p=subprocess.run(["adb","-s",serial,"shell","getprop","sys.boot_completed"],capture_output=True,timeout=15)
        if p.returncode==0 and p.stdout.strip()==b"1": break
        time.sleep(3)
    else: raise SystemExit("BOOT_FAILED: "+serial)
    subprocess.run(["adb","-s",serial,"shell","input","keyevent","KEYCODE_WAKEUP"],check=True)
    subprocess.run(["adb","-s",serial,"shell","wm","dismiss-keyguard"],check=True)
    subprocess.run(["adb","-s",serial,"shell","input","keyevent","82"],check=True)
    ready=time.monotonic()+180
    while time.monotonic()<ready:
        subprocess.run(["adb","-s",serial,"shell","am","start","-W","-a","android.settings.SETTINGS"],capture_output=True,timeout=30)
        focus=subprocess.run(["adb","-s",serial,"shell","dumpsys","window"],capture_output=True,timeout=30).stdout.decode(errors="replace")
        if any("mCurrentFocus" in line and "com.android.settings/" in line for line in focus.splitlines()):
            break
        time.sleep(3)
    else:
        raise SystemExit("INTERACTIVE_READY_FAILED: "+serial)
    subprocess.run(["adb","-s",serial,"shell","input","keyevent","KEYCODE_HOME"],check=True)
PY
adb version > evidence/android-host/adb-version.txt
emulator -version > evidence/android-host/emulator-version.txt 2>&1 || true
adb devices -l > evidence/android-host/devices.txt
python3 tools/android-incubator/acceptance.py --serial emulator-5554 --serial emulator-5556 --evidence evidence/android-acceptance
