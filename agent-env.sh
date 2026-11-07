#!/data/data/com.termux/files/usr/bin/bash
export SSH_AUTH_SOCK="$HOME/.ssh/platformula-agent.sock"
ssh-add -l >/dev/null 2>&1
case $? in
  2) ssh-agent -a "$SSH_AUTH_SOCK" >/dev/null || return 1 ;;
esac
ssh-add -l >/dev/null 2>&1 || ssh-add "$HOME/.ssh/id_ed25519"
