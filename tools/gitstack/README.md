# Pinned Gitstack donor

Source: https://github.com/stevearc/gitstack
Commit: `cd2b13e31f13cca7b8f65f877e3407aa0892c2c2`
License: MIT; upstream LICENSE is included unchanged.
Source SHA-256: `deefdda43b1730b3136e106ef77f2fa4d93211954bbc261e28829dbd07334614`.

The vendored Python file is byte-identical to upstream. `run.sh` verifies its
hash on every invocation and blocks self-update. Python 3.12 host and Python
3.14.6 Android/Termux passed the real local-repository scenario.

From an existing Git working directory, use an absolute path:

```bash
bash /path/to/Baseline/tools/gitstack/run.sh --help
```

The source must live in this branch's checkout; it is not yet merged into
Baseline canonical state. To verify before using it:

```bash
python3 tools/gitstack/verify.py tools/gitstack/gitstack.py
```

Proof covers split, previous-branch labels, navigation, two-branch push to a
local bare origin, pull into another checkout, restack after a lower-layer
fix, and refusal to rewrite dirty work. No personal repository history is
rewritten during this test. Real GitHub PR creation was not tested; PR/list
features require the authenticated GitHub CLI. Gitstack does not orchestrate
LLMs, transfer model quotas, implement wake words, or synchronize chat threads.

Use create/restack/rebase/pull only on work you intend to change. Do not run
upstream's scenario `reset` against a personal repository: it deletes branches
and resets hard. The upstream `list` command calls `gh pr list`, so it is not
an offline branch viewer. The included verifier never invokes that command.

## Repository setup diagnosed on the actual phone

This single-branch Baseline clone initially had no `origin/HEAD` and no
`origin/main`. Gitstack fell back to `master` and `show-base` failed. Fetching
`main` and setting the local remote HEAD fixes the default-branch discovery:

```bash
git fetch origin refs/heads/main:refs/remotes/origin/main
git remote set-head origin main
```

Use the repository's actual default branch in other projects. Existing local
branches must be preserved; these commands only refresh remote-tracking refs.
If there is no local default branch, create it at its fetched remote ref.
If `git merge-base HEAD origin/main` exits 1 and the checkout is shallow,
complete the history first:

```bash
if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
  git fetch --unshallow origin
fi
```

The S26 clone was shallow. After fetching the default branch, assigning
origin/HEAD and completing history, default-branch ancestry became available.
No reset, rebase or force push is needed for this setup.
