#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
role="${1:-}"; model_id="${2:-}"
case "$role" in s26|s25) ;; *) echo "usage: council-bootstrap.sh s26|s25 MODEL_ID [peer-ip]" >&2; exit 2;; esac
[[ -n "$model_id" ]] || { echo "BOOTSTRAP_BLOCKED: MODEL_ID required" >&2; exit 2; }
peer_ip="${3:-}"
root="$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
state="$HOME/.local/share/baseline"; mkdir -p "$state"; chmod 700 "$state"

git -C "$root" fetch origin codex/threadlocker-export-import
git -C "$root" merge --ff-only origin/codex/threadlocker-export-import
bash "$root/scripts/phone-entry.sh" "$role"

command -v claude >/dev/null 2>&1 || { echo "BOOTSTRAP_BLOCKED: CLI missing; run scripts/install-claude-termux.sh" >&2; exit 3; }
claude --version

[[ -n "${BASELINE_RECEIPT_KEY:-}" ]] || { echo "BOOTSTRAP_BLOCKED: BASELINE_RECEIPT_KEY missing; unsigned agents cannot enter Council" >&2; exit 4; }
python3 "$root/scripts/hydrate_repo.py" --model-id "$model_id" --receipt "$state/hydration-$model_id.json"

if [[ -n "$peer_ip" ]]; then
  [[ -n "${MIRROR_CODE:-}" ]] || { echo "BOOTSTRAP_BLOCKED: MIRROR_CODE missing" >&2; exit 5; }
  if [[ "$role" == s26 ]]; then
    python3 "$root/scripts/mirror_peer.py" --connect "$peer_ip" --role s26 --instance "$model_id" --message "HYDRATED:$model_id" --receipt "$state/mirror-$model_id.json"
  else
    python3 "$root/scripts/mirror_peer.py" --listen 0.0.0.0 --role s25 --instance "$model_id" --message "HYDRATED:$model_id" --receipt "$state/mirror-$model_id.json"
  fi
fi
echo "COUNCIL_ADMISSION_READY model=$model_id role=$role"
