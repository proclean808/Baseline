#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

if [[ "${PREFIX:-}" != /data/data/com.termux/files/usr ]]; then
  echo 'BLOCKED: run inside Termux on the phone.' >&2
  exit 2
fi

mkdir -p "$PREFIX/tmp"
export TMPDIR="$PREFIX/tmp"
export DISABLE_AUTOUPDATER=1

for tool in node npm npx python3; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "BLOCKED: missing $tool. Install Termux nodejs-lts and python packages first." >&2
    exit 2
  fi
done

echo '=== EXISTING CLAUDE ==='
if command -v claude >/dev/null 2>&1 && timeout 20 claude --version; then
  echo 'Existing Claude CLI responds; retaining it.'
else
  echo 'Installing pinned JavaScript Claude Code for Android/Termux.'
  npm install -g --no-audit --no-fund @anthropic-ai/claude-code@2.1.112
  hash -r
  timeout 20 claude --version
fi

mkdir -p "$HOME/.claude"
python3 - <<'PY'
import json, os, pathlib
path = pathlib.Path.home() / '.claude' / 'settings.json'
if path.exists():
    data = json.loads(path.read_text())
    if not isinstance(data, dict): raise SystemExit('BLOCKED: settings.json must be a JSON object')
else: data = {}
env = data.setdefault('env', {})
if not isinstance(env, dict): raise SystemExit('BLOCKED: settings.json env must be a JSON object')
env['DISABLE_AUTOUPDATER'] = '1'
temp = path.with_name('settings.json.tmp')
temp.write_text(json.dumps(data, indent=2) + '\n')
temp.chmod(0o600)
temp.replace(path)
PY

echo '=== REGISTER DESKTOP COMMANDER ==='
if ! timeout 20 claude mcp get desktop-commander >/dev/null 2>&1; then
  claude mcp add --scope user desktop-commander -- npx -y @wonderwhy-er/desktop-commander@0.2.51
fi

echo '=== VERIFY ==='
command -v claude
claude --version
claude mcp get desktop-commander
echo 'CLI installed and MCP registered. Run claude to sign in; use /mcp inside Claude to check live server connectivity.'
