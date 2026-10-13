#!/usr/bin/env bash
set -euo pipefail
baseline_root=$(cd -- "$(dirname -- "$0")/../.." && pwd)
task_kage_root="${HOME}/.local/share/statestack/kage-729873ec"
task_kage_pin=729873ec59f39847fa0ea87e3c7b6fb8a312d423
command -v git >/dev/null
command -v node >/dev/null
command -v npm >/dev/null
node -e 'if (Number(process.versions.node.split(".")[0]) < 20) process.exit(1)'
if [[ ! -d "$task_kage_root/.git" ]]; then
  git clone --depth 1 https://github.com/farmcan/kage.git "$task_kage_root"
fi
if [[ "$(git -C "$task_kage_root" rev-parse HEAD)" != "$task_kage_pin" ]]; then
  git -C "$task_kage_root" diff --quiet
  git -C "$task_kage_root" fetch origin "$task_kage_pin"
  git -C "$task_kage_root" checkout --detach "$task_kage_pin"
fi
cd "$task_kage_root"
npm ci --omit=dev --ignore-scripts
patch_path="$baseline_root/knowledge/donors/gitstack/kage-date-fixture.patch"
if ! git apply --reverse --check "$patch_path" 2>/dev/null; then
  git apply --check "$patch_path"
  git apply "$patch_path"
fi
node --input-type=module - <<'JS'
import {execFileSync} from 'node:child_process';
import {writeFileSync} from 'node:fs';
const revision=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
if(revision!=='729873ec59f39847fa0ea87e3c7b6fb8a312d423')throw new Error('KAGE source pin mismatch');
writeFileSync('build-info.json',JSON.stringify({revision:revision.slice(0,12),source:'pinned-git-checkout',installedAt:new Date().toISOString()})+'\n');
JS
node src/cli.js --version
node --test
printf 'Installed. Start the local viewer with: node %q serve --host 127.0.0.1 --port 9876 --read-only\n' "$task_kage_root/src/cli.js"
