#!/data/data/com.termux/files/usr/bin/bash
set -eu
case "${1:-}" in claude|codex|gemini|grok) ;; *) exit 2;; esac
command -v "$1" >/dev/null
exec tmux new-session -A -s "pf-$1" "$1"
