#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

termux_prefix=/data/data/com.termux/files/usr
if [[ ! -x "$termux_prefix/bin/node" || ! -d /data/data/com.termux/files/home ]]; then
  echo 'BLOCKED: run this in Termux on an Android phone.' >&2
  exit 2
fi
export PREFIX="$termux_prefix"
export TMPDIR="$PREFIX/tmp"
export DISABLE_AUTOUPDATER=1
mkdir -p "$TMPDIR" "$HOME/.local/bin" "$HOME/.local/share/baseline/claude-cli" "$HOME/.local/share/baseline/mcp"

missing=()
if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then missing+=(nodejs-lts); fi
if ! command -v python3 >/dev/null 2>&1; then missing+=(python); fi
if ! command -v timeout >/dev/null 2>&1; then missing+=(coreutils); fi
if ((${#missing[@]})); then
  command -v pkg >/dev/null 2>&1 || { echo 'BLOCKED: Termux pkg command missing.' >&2; exit 2; }
  pkg install -y "${missing[@]}"
fi
for tool in node npm python3 timeout; do
  command -v "$tool" >/dev/null 2>&1 || { echo "BLOCKED: missing $tool after package install." >&2; exit 2; }
done

cli="$HOME/.local/share/baseline/claude-cli/node_modules/@anthropic-ai/claude-code/cli.js"
if [[ ! -f "$cli" ]] || [[ $("$PREFIX/bin/node" "$cli" --version) != '2.1.112 (Claude Code)' ]]; then
  npm install --prefix "$HOME/.local/share/baseline/claude-cli" --no-save --no-audit --no-fund @anthropic-ai/claude-code@2.1.112
fi
cat > "$HOME/.local/bin/claude" <<'SH'
#!/data/data/com.termux/files/usr/bin/bash
exec /data/data/com.termux/files/usr/bin/node "$HOME/.local/share/baseline/claude-cli/node_modules/@anthropic-ai/claude-code/cli.js" "$@"
SH
chmod 700 "$HOME/.local/bin/claude"
global_cli="$PREFIX/bin/claude"
legacy_target=../lib/node_modules/claude-code-termux/bin/claude-termux.js
if [[ -L "$global_cli" && $(readlink "$global_cli") == "$legacy_target" ]]; then
  backup="$PREFIX/bin/claude.termux-edition"
  if [[ -e "$backup" || -L "$backup" ]]; then
    echo "BLOCKED: legacy launcher backup already exists at $backup." >&2
    exit 2
  fi
  mv "$global_cli" "$backup"
  ln -s "$HOME/.local/bin/claude" "$global_cli"
fi

python3 - <<'PY'
import json
from pathlib import Path
home = Path.home()
line = 'export PATH="$HOME/.local/bin:$PATH"'
for name in ('.bashrc', '.profile'):
    path = home / name
    content = path.read_text() if path.exists() else ''
    if not content.rstrip().endswith(line):
        path.write_text(content.rstrip() + '\n' + line + '\n')
settings = home / '.claude/settings.json'
settings.parent.mkdir(exist_ok=True)
data = json.loads(settings.read_text()) if settings.exists() else {}
if not isinstance(data, dict): raise SystemExit('BLOCKED: Claude settings must be a JSON object')
env = data.setdefault('env', {})
if not isinstance(env, dict): raise SystemExit('BLOCKED: Claude env must be a JSON object')
env['DISABLE_AUTOUPDATER'] = '1'
temp = settings.with_suffix('.json.tmp')
temp.write_text(json.dumps(data, indent=2) + '\n')
temp.chmod(0o600)
temp.replace(settings)
PY
export PATH="$HOME/.local/bin:$PATH"
echo '=== CLAUDE ==='
claude --version

server="$HOME/.local/share/baseline/mcp/node_modules/@wonderwhy-er/desktop-commander/dist/index.js"
if [[ ! -f "$server" ]]; then
  npm install --prefix "$HOME/.local/share/baseline/mcp" --no-save --no-audit --no-fund @wonderwhy-er/desktop-commander@0.2.51
fi
if ! timeout 20 claude mcp get desktop-commander 2>&1 | grep -q 'Status:.*Connected'; then
  claude mcp remove desktop-commander -s user >/dev/null 2>&1 || true
  claude mcp add --scope user desktop-commander -- "$PREFIX/bin/node" "$server"
fi
echo '=== MCP ==='
claude mcp get desktop-commander
echo '=== AUTH ==='
if ! claude auth status >/dev/null 2>&1; then
  claude auth login
fi
claude auth status --text
echo '=== BASELINE CHECKOUT ==='
missing=()
if ! command -v git >/dev/null 2>&1; then missing+=(git); fi
if ! command -v gh >/dev/null 2>&1; then missing+=(gh); fi
if ((${#missing[@]})); then pkg install -y "${missing[@]}"; fi
if ! gh auth status >/dev/null 2>&1; then gh auth login --hostname github.com --git-protocol https --web; fi
if [[ ! -d "$HOME/Baseline/.git" ]]; then
  gh repo clone proclean808/Baseline "$HOME/Baseline" -- --depth 1 --branch codex/threadlocker-export-import --single-branch
fi
branch=$(git -C "$HOME/Baseline" branch --show-current)
if [[ "$branch" != codex/threadlocker-export-import ]]; then
  echo "BLOCKED: ~/Baseline is on $branch; select the intended branch manually." >&2
  exit 2
fi
git -C "$HOME/Baseline" pull --ff-only
node "$HOME/Baseline/scripts/context-entry.mjs" > "$HOME/.local/share/baseline/last-context-entry.log"
echo 'BASELINE_ENTRY_READY: monorepo context saved locally.'
