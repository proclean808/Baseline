#!/data/data/com.termux/files/usr/bin/sh
set -eu
ROLE=${1:-}
REPO_ROOT=${2:-$HOME/Baseline}
case "$ROLE" in alpha|beta) ;; *) echo "usage: install-phone-services.sh alpha|beta [repo-root]" >&2; exit 2;; esac
PREFIX=${PREFIX:-$(dirname "$(dirname "$(command -v syncthing)")")}
SVDIR="$PREFIX/var/service"
export SVDIR
WATCHER="$REPO_ROOT/scripts/council-phone-watcher.mjs"
if [ ! -f "$WATCHER" ]; then
  WATCHER="$HOME/.local/share/baseline-council/phone-watcher.mjs"
fi
if [ ! -x "$PREFIX/bin/syncthing" ] || [ ! -x "$PREFIX/bin/node" ]; then
  echo "syncthing and node must be installed in Termux first" >&2; exit 2
fi
if [ ! -f "$WATCHER" ] || [ ! -x "$PREFIX/bin/sv-enable" ]; then
  echo "watcher source or termux-services is missing" >&2; exit 2
fi
mkdir -p "$SVDIR/syncthing" "$SVDIR/council-watcher"
cat > "$SVDIR/syncthing/run" <<EOF
#!/data/data/com.termux/files/usr/bin/sh
export HOME="$HOME"
export PATH="$PREFIX/bin"
exec "$PREFIX/bin/syncthing" --home="$HOME/.local/state/syncthing" serve --no-browser --no-restart >> "$HOME/syncthing-runtime.log" 2>&1
EOF
cat > "$SVDIR/council-watcher/run" <<EOF
#!/data/data/com.termux/files/usr/bin/sh
export HOME="$HOME"
export PATH="$PREFIX/bin"
exec "$PREFIX/bin/node" "$WATCHER" --role="$ROLE" >> "$HOME/council-phone-watcher.log" 2>&1
EOF
chmod 700 "$SVDIR/syncthing/run" "$SVDIR/council-watcher/run"
"$PREFIX/bin/sv-enable" syncthing
"$PREFIX/bin/sv-enable" council-watcher
"$PREFIX/bin/sv" up syncthing
"$PREFIX/bin/sv" up council-watcher
echo "Council phone services enabled for $ROLE."
