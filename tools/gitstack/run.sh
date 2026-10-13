#!/usr/bin/env bash
set -euo pipefail
gitstack_dir=$(cd -- "$(dirname -- "$0")" && pwd)
expected=deefdda43b1730b3136e106ef77f2fa4d93211954bbc261e28829dbd07334614
printf '%s  %s\n' "$expected" "$gitstack_dir/gitstack.py" | sha256sum --check --status
if [[ "${1-}" == update ]]; then
  printf 'Pinned donor: update through a reviewed commit and checksum.\n' >&2
  exit 2
fi
exec python3 "$gitstack_dir/gitstack.py" "$@"
