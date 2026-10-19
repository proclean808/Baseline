#!/usr/bin/env python3
"""Real Android emulator acceptance only. Never authorizes physical phones."""
import argparse
import datetime as dt
import hashlib
import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serial', action='append', required=True)
    p.add_argument('--evidence', type=pathlib.Path, required=True)
    a = p.parse_args()
    if len(a.serial) != 2 or len(set(a.serial)) != 2:
        p.error('Exactly two distinct emulator serials required')
    if not all(re.fullmatch(r'emulator-\d+', s) for s in a.serial):
        p.error('Only explicit emulator serials allowed; physical phones refused')
    a.evidence.mkdir(parents=True, exist_ok=False)
    results = []

    def record(name, status, detail):
        results.append(dict(test=name, status=status, detail=detail,
                            observed_at=dt.datetime.now(dt.timezone.utc).isoformat()))
        (a.evidence / 'results.json').write_text(json.dumps(results, indent=2))

    if not shutil.which('adb'):
        record('environment', 'BLOCKED', 'adb executable unavailable; no Android calls made')
        return 2

    def run(serial, *args):
        r = subprocess.run(['adb', '-s', serial, *args], capture_output=True, timeout=30)
        with (a.evidence / 'commands.jsonl').open('a') as f:
            f.write(json.dumps(dict(serial=serial, args=args, code=r.returncode,
                                    stderr=r.stderr.decode(errors='replace'))) + '\n')
        if r.returncode:
            raise RuntimeError(r.stderr.decode(errors='replace'))
        return r.stdout

    def wait_for(serial, predicate, timeout=60):
        until = time.monotonic() + timeout
        while time.monotonic() < until:
            try:
                if predicate():
                    return
            except (RuntimeError, subprocess.TimeoutExpired):
                pass  # ADB can be briefly unavailable during reconnection.
            time.sleep(1)
        raise TimeoutError('verification deadline expired: ' + serial)

    def focused(serial):
        return run(serial, 'shell', 'dumpsys', 'window', 'windows').decode(errors='replace')

    def screenshot(serial, label):
        b = run(serial, 'exec-out', 'screencap', '-p')
        if b[:8] != b'\x89PNG\r\n\x1a\n' or len(b) < 24:
            raise ValueError('Invalid screenshot')
        width, height = struct.unpack('>II', b[16:24])
        if not width or not height:
            raise ValueError('Empty screenshot dimensions')
        path = a.evidence / (serial + '-' + label + '.png')
        path.write_bytes(b)
        return dict(file=path.name, width=width, height=height,
                    sha256=hashlib.sha256(b).hexdigest())

    # Verify BOTH targets before the first mutating call.
    try:
        for serial in a.serial:
            if run(serial, 'shell', 'getprop', 'ro.kernel.qemu').strip() != b'1':
                raise ValueError('Target is not verified as an emulator: ' + serial)
            if run(serial, 'shell', 'getprop', 'sys.boot_completed').strip() != b'1':
                raise ValueError('Emulator not booted: ' + serial)
        ids = [run(s, 'shell', 'settings', 'get', 'secure', 'android_id').strip() for s in a.serial]
        if any(i in (b'', b'null') for i in ids) or ids[0] == ids[1]:
            raise ValueError('Distinct Android identities not verified')
        record('two_android_instances', 'PASS', 'Two booted emulators; distinct Android IDs')
    except Exception as e:
        record('two_android_instances', 'BLOCKED', str(e))
        return 2

    for serial in a.serial:
        for test in ('capture', 'authorized_input', 'reconnection', 'app_recovery'):
            try:
                if test == 'capture':
                    detail = screenshot(serial, 'before')
                elif test == 'authorized_input':
                    run(serial, 'shell', 'am', 'start', '-W', '-a', 'android.settings.SETTINGS')
                    wait_for(serial, lambda: any('mCurrentFocus' in line and 'com.android.settings/' in line
                                                 for line in focused(serial).splitlines()))
                    detail = screenshot(serial, 'settings')
                    run(serial, 'shell', 'input', 'keyevent', 'KEYCODE_HOME')
                    wait_for(serial, lambda: any('mCurrentFocus' in line and 'com.android.settings/' not in line
                                                 and 'null' not in line for line in focused(serial).splitlines()))
                    detail['after_input'] = screenshot(serial, 'home')
                elif test == 'reconnection':
                    run(serial, 'reconnect')
                    wait_for(serial, lambda: run(serial, 'get-state').strip() == b'device')
                    detail = screenshot(serial, 'reconnected')
                else:
                    run(serial, 'shell', 'am', 'force-stop', 'com.android.settings')
                    run(serial, 'shell', 'am', 'start', '-W', '-a', 'android.settings.SETTINGS')
                    wait_for(serial, lambda: any('mCurrentFocus' in line and 'com.android.settings/' in line
                                                 for line in focused(serial).splitlines()))
                    detail = dict(scope='Settings app restart only; not remote MCP recovery',
                                  capture=screenshot(serial, 'recovered'))
                record(serial + ':' + test, 'PASS', detail)
            except Exception as e:
                record(serial + ':' + test, 'FAIL', str(e))
                break
        try:
            (a.evidence / (serial + '-logcat.txt')).write_bytes(
                run(serial, 'logcat', '-d', '-t', '500'))
        except Exception as e:
            record(serial + ':log_collection', 'FAIL', str(e))
    record('native_mcp_recovery', 'BLOCKED', 'Native remote-control APK not yet installed or tested')
    return 2


if __name__ == '__main__':
    sys.exit(main())
