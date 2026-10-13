#!/usr/bin/env bash
# Scoped S26 installation: reuse qualified programs; no package upgrades or login changes.
set -Eeuo pipefail
umask 077
trap 'printf "Agentctl installation failed at line %s.\n" "$LINENO" >&2' ERR

termux_prefix="${PREFIX:-/data/data/com.termux/files/usr}"
case "$termux_prefix" in
  /data/data/com.termux/files/usr) ;;
  *) printf 'This installer requires native Termux.\n' >&2; exit 1 ;;
esac
[[ "$(uname -m)" == aarch64 ]] || { printf 'Qualified target is aarch64.\n' >&2; exit 1; }
[[ "$(getprop ro.product.model)" == SM-S948U1 ]] || { printf 'This runtime pin is qualified for this S26 only.\n' >&2; exit 1; }
for command in python3 node sha256sum; do
  command -v "$command" >/dev/null || { printf 'Missing existing prerequisite: %s\n' "$command" >&2; exit 1; }
done
[[ "$(command -v python3)" == "$termux_prefix/bin/python3" ]] || { printf 'Python must be the native Termux runtime.\n' >&2; exit 1; }
export TMPDIR="$termux_prefix/tmp"
source_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
controller="$source_dir/agentctl.py"
[[ -f "$controller" ]] || { printf 'Companion agentctl.py is missing.\n' >&2; exit 1; }
python3 "$controller" doctor

python3 - "$controller" <<'PY'
import hashlib,os,sys,tempfile
from pathlib import Path
source=Path(sys.argv[1]);data=source.read_bytes()
home=Path.home();root=home/'.local/share/statestack/agentctl';root.mkdir(parents=True,exist_ok=True,mode=0o700)
assert not root.is_symlink() and root.stat().st_uid==os.getuid()
root.chmod(0o700)
bin_dir=home/'.local/bin';bin_dir.mkdir(parents=True,exist_ok=True)
assert not bin_dir.is_symlink()
wrapper=('#!'+str(Path('/data/data/com.termux/files/usr/bin/bash'))+'\nset -Eeuo pipefail\nexport TMPDIR="/data/data/com.termux/files/usr/tmp"\nexec "/data/data/com.termux/files/usr/bin/python3" "'+str(root/'agentctl.py')+'" "$@"\n').encode()
for path,payload,mode in [(root/'agentctl.py',data,0o600),(bin_dir/'agentctl',wrapper,0o700)]:
 if path.exists():
  assert not path.is_symlink() and path.is_file()
  if path.read_bytes()==payload:continue
  fd,backup=tempfile.mkstemp(prefix=path.name+'-prior-',dir=root)
  with os.fdopen(fd,'wb') as f:f.write(path.read_bytes())
  os.chmod(backup,0o600)
 fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'-',dir=path.parent)
 with os.fdopen(fd,'wb') as f:f.write(payload)
 os.chmod(tmp,mode);os.replace(tmp,path)
 print(str(path),hashlib.sha256(payload).hexdigest())
PY
"$HOME/.local/bin/agentctl" doctor
printf 'Installed: %s\n' "$HOME/.local/bin/agentctl"
printf 'Commands: doctor, claude, opencode, context, voice, stt, tts PRIVATE_TEXT_FILE\n'
