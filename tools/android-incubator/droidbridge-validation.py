#!/usr/bin/env python3
"""Real emulator APK smoke; never equates ADB control with DroidBridge MCP acceptance."""
import hashlib,json,pathlib,subprocess,time,zipfile
ROOT=pathlib.Path("evidence/droidbridge"); ROOT.mkdir(parents=True,exist_ok=True)
APK=pathlib.Path("droidbridge.apk")
EXPECTED="198d654abf13ec739eeba176f9438fd8e6ef40be63b5c97a9d31f5ced32f125e"
PKG="com.droidbridge.standalone"
results=[]
def record(serial,test,status,evidence):
    results.append(dict(serial=serial,test=test,status=status,evidence=evidence,timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())))
def adb(serial,*args,check=True):
    p=subprocess.run(["adb","-s",serial,*args],capture_output=True,timeout=120)
    with (ROOT/"commands.jsonl").open("a") as f:
        f.write(json.dumps(dict(serial=serial,args=args,returncode=p.returncode,stdout=p.stdout.decode(errors="replace")[:16000],stderr=p.stderr.decode(errors="replace")[:4000]))+"\n")
    if check and p.returncode: raise RuntimeError(str(args)+":"+p.stderr.decode(errors="replace"))
    return p.stdout
try:
    digest=hashlib.sha256(APK.read_bytes()).hexdigest()
    assert digest==EXPECTED, "APK digest mismatch"
    with zipfile.ZipFile(APK) as z:
        libs=[n for n in z.namelist() if n.startswith("lib/x86_64/")]
    assert libs, "Release APK lacks x86_64 native libraries"
    record(None,"pinned_apk_integrity","PASS",dict(sha256=digest,x86_64_libraries=libs))
    for serial in ("emulator-5554","emulator-5556"):
        try:
            assert adb(serial,"shell","getprop","ro.kernel.qemu").strip()==b"1", "Refusing non-emulator target"
            target=ROOT/serial;target.mkdir(exist_ok=True)
            installed=adb(serial,"install","--no-streaming","-r",str(APK)).decode()
            assert "Success" in installed,installed
            record(serial,"apk_install","PASS",installed)
            adb(serial,"logcat","-c")
            out=adb(serial,"shell","am","start","-W","-n",PKG+"/.MainActivity").decode()
            time.sleep(8)
            pid=adb(serial,"shell","pidof",PKG,check=False).strip().decode()
            assert pid,"App process absent after launch"
            adb(serial,"shell","uiautomator","dump","/data/local/tmp/droidbridge-ui.xml")
            xml=adb(serial,"shell","cat","/data/local/tmp/droidbridge-ui.xml")
            (target/"ui.xml").write_bytes(xml)
            png=adb(serial,"exec-out","screencap","-p")
            assert png.startswith(b"\x89PNG\r\n\x1a\n")
            (target/"app-launch.png").write_bytes(png)
            focus=adb(serial,"shell","dumpsys","window").decode(errors="replace")
            (target/"window.txt").write_text(focus)
            assert any("mCurrentFocus" in x and PKG in x for x in focus.splitlines()),"DroidBridge not foreground"
            record(serial,"apk_foreground_launch","PASS",dict(pid=pid,launch=out,screenshot_sha256=hashlib.sha256(png).hexdigest()))
            adb(serial,"shell","am","force-stop",PKG)
            adb(serial,"shell","am","start","-W","-n",PKG+"/.MainActivity")
            time.sleep(4)
            assert adb(serial,"shell","pidof",PKG,check=False).strip(),"No app process after restart"
            record(serial,"apk_relaunch","PASS","Actual force-stop and explicit launch; does not prove automatic recovery")
            record(serial,"native_mcp_capture_input_reconnect_recovery","BLOCKED","First-run agent setup, Accessibility/capture consent and local MCP token not yet configured. ADB smoke is not MCP acceptance.")
        except Exception as e:
            record(serial,"apk_smoke","FAIL",str(e))
        finally:
            (ROOT/(serial+"-logcat.txt")).write_bytes(adb(serial,"logcat","-d","-t","700",check=False))
except Exception as e:
    record(None,"preflight","FAIL",str(e))
finally:
    (ROOT/"results.json").write_text(json.dumps(results,indent=2))
    for p in ROOT.rglob("*"):
        if p.is_file() and p.name!="SHA256SUMS.txt":
            with (ROOT/"SHA256SUMS.txt").open("a") as f:f.write(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+str(p)+"\n")
raise SystemExit(1 if any(r["status"]=="FAIL" for r in results) else 2)
