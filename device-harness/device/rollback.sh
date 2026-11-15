#!/bin/sh
# Restore the files saved by bootstrap.sh. Default: the most recent backup. Dry run unless --apply.
#   sh rollback.sh [backup.tar] [--apply]
set -eu
H="${HOME:?}"
STATE="$H/.local/state/fe-dev"
B=""
APPLY=0
for a in "$@"; do
  case "$a" in
    --apply) APPLY=1 ;;
    *) B="$a" ;;
  esac
done
[ -n "$B" ] || B=$(cat "$STATE/last-backup" 2>/dev/null || true)
[ -n "$B" ] && [ -f "$B" ] || { echo "no backup found (pass a path)"; exit 2; }
echo "backup: $B"
tar -tf "$B" | sed 's/^/  contains: /'
if [ $APPLY = 1 ]; then
  tar -xpf "$B" -C /
  echo "restored. If sshd config changed: sv restart \"$PREFIX/var/service/sshd\" from a channel that is NOT this ssh session."
  printf '{"at":"%s","step":"rollback","result":"%s"}\n' "$(date -u +%FT%TZ)" "$B" >> "$STATE/bootstrap.jsonl"
else
  echo "dry run; re-run with --apply to restore"
fi
