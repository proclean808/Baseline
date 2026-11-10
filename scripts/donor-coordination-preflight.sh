#!/usr/bin/env bash
# Read-only preflight for S26/S25 Termux or Linux. Does not install packages,
# connect hosted services, alter agent hooks, or read private vault content.
set -u
printf 'PlatFormula donor coordination preflight\n'
printf 'UTC: '; date -u +%FT%TZ
printf 'Host: '; uname -sm
for bin in node npm git claude codex hermes sqlite3; do
  if command -v "$bin" >/dev/null 2>&1; then
    printf '%-9s %s\n' "$bin" "$(command -v "$bin")"
  else
    printf '%-9s MISSING\n' "$bin"
  fi
done
if command -v node >/dev/null 2>&1; then
  node -p '"Node " + process.version + "; sqlite builtin: " + (typeof require("node:sqlite").DatabaseSync)' 2>&1 || true
fi
if command -v git >/dev/null 2>&1; then
  printf 'Git repository: '
  git rev-parse --show-toplevel 2>/dev/null || echo NONE
fi
printf 'Obsidian Android package: '
if command -v pm >/dev/null 2>&1; then pm list packages 2>/dev/null | grep -F 'md.obsidian' || echo 'not observed'; else echo 'not checked'; fi
printf 'NO INSTALL OR NETWORK AUTHORIZATION PERFORMED\n'
