#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

role="${1:-}"
case "$role" in s26|s25) ;; *) echo 'usage: phone-entry.sh s26|s25 [--location] [--speak]' >&2; exit 2 ;; esac
shift
location=0
speak=0
for flag in "$@"; do
  case "$flag" in --location) location=1 ;; --speak) speak=1 ;; *) echo "unknown option: $flag" >&2; exit 2 ;; esac
done

root="$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
for required in AGENTS.md docs/CONTEXT.md protocols/COUNCIL_ENTRY_EXIT.md; do
  if [[ ! -f "$root/$required" ]]; then echo "ENTRY_BLOCKED: missing $required" >&2; exit 1; fi
done
command -v python3 >/dev/null || { echo 'ENTRY_BLOCKED: python3 missing' >&2; exit 1; }

state="$HOME/.local/share/baseline"
mkdir -p "$state"
chmod 700 "$state"

capture() {
  local name="$1"; shift
  rm -f "$state/$name.json"
  if command -v "$1" >/dev/null 2>&1; then
    timeout 8 "$@" >"$state/$name.json.tmp" 2>"$state/$name.err" || true
    if python3 -m json.tool "$state/$name.json.tmp" >/dev/null 2>&1; then
      mv -f "$state/$name.json.tmp" "$state/$name.json"
      chmod 600 "$state/$name.json"
    else
      rm -f "$state/$name.json.tmp"
      echo "UNAVAILABLE $name (see $state/$name.err)" >&2
    fi
  else
    echo "UNAVAILABLE $name: $1 missing" >&2
  fi
}

if command -v termux-wake-lock >/dev/null 2>&1; then
  timeout 3 termux-wake-lock || echo 'UNAVAILABLE wake-lock: check Termux:API' >&2
else
  echo 'UNAVAILABLE wake-lock: install Termux:API app and termux-api package' >&2
fi
capture battery termux-battery-status
capture wifi termux-wifi-connectioninfo
if (( location )); then capture location termux-location -p network -r once; fi

ROLE="$role" STATE="$state" INCLUDE_LOCATION="$location" python3 - <<'PY'
import datetime, json, os, pathlib
p = pathlib.Path(os.environ['STATE'])
report = {'schema':'baseline.phone-entry.v1', 'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'role':os.environ['ROLE']}
for item in ('battery','wifi','location'):
    if item == 'location' and os.environ['INCLUDE_LOCATION'] != '1': continue
    file = p / (item + '.json')
    if file.exists():
        try: report[item] = json.loads(file.read_text())
        except (ValueError, OSError): report[item] = {'status':'unavailable'}
tmp = p / 'snapshot.json.tmp'
tmp.write_text(json.dumps(report, indent=2) + '\n')
tmp.chmod(0o600)
tmp.replace(p / 'snapshot.json')
print(f"ENTRY_READY role={report['role']} snapshot={p / 'snapshot.json'}")
PY

if (( speak )); then
  if command -v termux-tts-speak >/dev/null 2>&1; then termux-tts-speak "Baseline $role ready" || true; fi
fi
if command -v termux-notification >/dev/null 2>&1; then
  timeout 3 termux-notification --id 2627 --title 'Baseline' --content "$role context ready" >/dev/null 2>&1 || true
fi
printf 'Context: %s\n' "$root/docs/CONTEXT.md"
for document in AGENTS.md docs/CONTEXT.md protocols/COUNCIL_ENTRY_EXIT.md; do
  printf '\n=== %s ===\n' "$document"
  cat "$root/$document"
done
printf 'A wake lock keeps the CPU active; it does not unlock or turn on the display.\n'
