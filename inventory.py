import subprocess,json,datetime
commands=['getprop ro.product.model','adb devices -l','adb shell pm list users','adb shell pm list packages --user 0','adb shell pm list packages --user 95','ssh -V','dpkg-query -W']
results=[]
for command in commands:
 p=subprocess.run(command,shell=True,text=True,capture_output=True,timeout=20)
 results.append(dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),command=command,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
print(json.dumps(results,indent=2))
