#!/bin/sh
# device-harness read-only inventory. Changes nothing. Prints KEY=VALUE and tagged lines only.
# Never prints file contents, tokens, or key material: only names, counts and match flags.
# Usage (on device):  sh inventory.sh      (the harness also streams it over a transport)

H="${HOME:-/data/data/com.termux/files/home}"
P="${PREFIX:-/data/data/com.termux/files/usr}"

echo "inv_version=1"
echo "termux_prefix=$([ -d "$P" ] && echo yes || echo no)"
for b in sshd sv runsvdir termux-wake-lock tailscale cloudflared rish adb node gh claude; do
  if command -v "$b" >/dev/null 2>&1; then echo "bin_$b=yes"; else echo "bin_$b=no"; fi
done

# Launch paths that may start the same daemons (names only).
pattern='sshd|desktop-commander|runsvdir|service-daemon|sv-enable|pf-recover|pf-phone-watchdog|kora'
scan() {
  for f in "$@"; do
    [ -f "$f" ] || continue
    hits=$(grep -Eo "$pattern" "$f" 2>/dev/null | sort -u | tr '\n' ',' | sed 's/,$//')
    [ -n "$hits" ] && echo "launcher $f :: $hits"
  done
}
scan "$H"/.termux/boot/* "$H"/.bashrc "$H"/.profile "$H"/.bash_profile "$P"/etc/bash.bashrc "$H"/.local/bin/pf-* "$P"/var/service/*/run
if command -v crontab >/dev/null 2>&1; then
  crontab -l 2>/dev/null | grep -Ec "$pattern" | sed 's/^/cron_matching_lines=/'
fi

# runit services and their status
if [ -d "$P/var/service" ]; then
  for s in "$P"/var/service/*; do
    [ -d "$s" ] || continue
    n=$(basename "$s")
    echo "service $n :: down_file=$([ -f "$s/down" ] && echo yes || echo no) :: $(sv status "$s" 2>&1 | head -1)"
  done
fi

# Processes of interest with parent PID (to see which launcher owns them)
for pat in '[r]unsvdir' '[r]unsv ' '[s]shd' '[d]esktop-commander' '[s]ervice-daemon' '[c]loudflared' '[t]ailscaled'; do
  pgrep -f "$pat" 2>/dev/null | while read -r pid; do
    ppid=$(awk '/^PPid:/{print $2}' "/proc/$pid/status" 2>/dev/null)
    name=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | cut -c1-80)
    echo "proc $pid ppid=$ppid :: $name"
  done
done

# Listening TCP ports (from /proc, no netstat needed). Format: listen <port> <uid>
for f in /proc/net/tcp /proc/net/tcp6; do
  [ -r "$f" ] || continue
  awk 'NR>1 && $4=="0A" { split($2,a,":"); print "listen_hex " a[2] " " $8 }' "$f" 2>/dev/null
done

echo "wake_lock_hint=check Termux notification for 'wake lock held'"
echo "inv_end=1"
