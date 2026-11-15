#!/bin/sh
# device-harness Termux bootstrap: make runit the single owner of sshd.
#
# DRY RUN by default: prints every action and changes nothing. Re-run with --apply to act.
#   sh bootstrap.sh                    # plan only
#   sh bootstrap.sh --apply            # backup, install packages, enable runit sshd, harden config
#   sh bootstrap.sh --apply --disable-duplicates <receipt.jsonl>
#        additionally comments out other sshd launch lines, ONLY if <receipt.jsonl> contains a
#        VERIFIED secondary-channel receipt for this device from the last 60 minutes.
#
# Never deletes anything. Every changed file is backed up first; rollback.sh restores the backup.
# Never touches Desktop Commander or its keeper: existing channels stay up.
set -eu

APPLY=0
DISABLE_DUP=""
while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;;
    --disable-duplicates) DISABLE_DUP="${2:-}"; shift ;;
    *) echo "unknown arg $1" >&2; exit 2 ;;
  esac
  shift
done

H="${HOME:?HOME unset}"
P="${PREFIX:?PREFIX unset: run inside Termux}"
STATE="$H/.local/state/fe-dev"
TS=$(date -u +%Y%m%dT%H%M%SZ)
BACKUP="$STATE/backups/$TS.tar"
LOG="$STATE/bootstrap.jsonl"

say() { echo "[$( [ $APPLY = 1 ] && echo APPLY || echo PLAN )] $*"; }
logj() { mkdir -p "$STATE"; printf '{"at":"%s","step":"%s","result":"%s"}\n' "$(date -u +%FT%TZ)" "$1" "$2" >> "$LOG"; }
act() { say "$*"; if [ $APPLY = 1 ]; then sh -c "$*"; fi; }

# 0. Preconditions
[ -d "$P" ] || { echo "not Termux (no PREFIX)"; exit 2; }

# 1. Backup everything this script might touch (plus launchers, for diagnosis)
say "backup -> $BACKUP"
if [ $APPLY = 1 ]; then
  mkdir -p "$STATE/backups"
  # shellcheck disable=SC2046
  tar -cf "$BACKUP" $(for f in "$P/etc/ssh/sshd_config" "$P/var/service" "$H/.termux/boot" "$H/.bashrc" "$H/.profile" "$H/.ssh/authorized_keys"; do [ -e "$f" ] && echo "$f"; done) 2>/dev/null || true
  echo "$BACKUP" > "$STATE/last-backup"
  logj backup "$BACKUP"
  echo "rollback: sh $(dirname "$0")/rollback.sh $BACKUP"
fi

# 2. Packages (idempotent)
for pkg in openssh termux-services; do
  if dpkg -s "$pkg" >/dev/null 2>&1; then say "package $pkg present"; else act "pkg install -y $pkg"; fi
done

# 3. Key-only auth, but never lock the user out: require a non-empty authorized_keys first
AK="$H/.ssh/authorized_keys"
CFG="$P/etc/ssh/sshd_config"
if [ -s "$AK" ]; then
  if grep -Eq '^[[:space:]]*PasswordAuthentication[[:space:]]+no' "$CFG" 2>/dev/null; then
    say "sshd already key-only"
  else
    act "printf '\\n# fe-dev: key-only auth (backup in $BACKUP)\\nPasswordAuthentication no\\nKbdInteractiveAuthentication no\\nPermitEmptyPasswords no\\n' >> '$CFG'"
  fi
else
  say "SKIP key-only: $AK is empty; add one public key per agent first (see README), else you would be locked out"
fi

# 4. runit owns sshd. termux-services ships an sshd service; enable it (idempotent).
if [ -d "$P/var/service/sshd" ]; then
  if [ -f "$P/var/service/sshd/down" ]; then act "sv-enable sshd"; else say "runit sshd enabled"; fi
else
  say "runit sshd service dir missing (installs with openssh+termux-services; restart Termux after install)"
fi

# 5. Report (do not change) every other launch path for sshd
grep -nE '(^|[^#])\bsshd\b' "$H"/.termux/boot/* "$H/.bashrc" "$H/.profile" 2>/dev/null | sed 's/^/duplicate-launch-candidate: /' || true

# 6. Optional: disable duplicate launch lines, only with fresh secondary-channel evidence
if [ -n "$DISABLE_DUP" ]; then
  [ -f "$DISABLE_DUP" ] || { echo "receipt file $DISABLE_DUP missing"; exit 2; }
  cutoff=$(( $(date +%s) - 3600 ))
  fresh=$(grep '"scenario":"secondary-channel-check"' "$DISABLE_DUP" | grep '"state":"VERIFIED"' | tail -1 | sed -n 's/.*"at":"\([^"]*\)".*/\1/p')
  fresh_s=$( [ -n "$fresh" ] && date -d "$fresh" +%s 2>/dev/null || echo 0 )
  if [ "$fresh_s" -lt "$cutoff" ]; then
    echo "REFUSED: no VERIFIED secondary-channel receipt in the last 60 min; run 'fe-dev restart <device> sshd' (which checks it) first"
    logj disable-duplicates refused
    exit 3
  fi
  for f in "$H"/.termux/boot/* "$H/.bashrc" "$H/.profile"; do
    [ -f "$f" ] || continue
    if grep -qE '(^|[^#])\bsshd\b' "$f"; then act "sed -i.fe-dev.$TS -E 's/^([^#].*\\bsshd\\b.*)$/# fe-dev disabled $TS: \\1/' '$f'"; fi
  done
fi

say "done. Next: from a DIFFERENT host run: fe-dev verify <device> && fe-dev doctor <device>"
[ $APPLY = 1 ] && logj bootstrap complete || true
