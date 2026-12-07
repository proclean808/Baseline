# 2026-12-07 — PF1-CONT-001 continuity preflight
Status: PARTIAL / noncanonical proposal. No execution grant or signed acceptance receipt is claimed.

## Observed evidence
Read-only terminal connector calls returned:
- S26 SM-S948U1: process 15887, branch codex/threadlocker-export-import, HEAD 9e9f9bf, Node v26.13.1, untracked work present, bd not found.
- S25 SM-S938U1: process 13549, same branch, HEAD 935cf78, Node v24.22.2, untracked work present, bd not found.
- S26 process 24295 and S25 process 16367: package entry uses scripts/context-entry.mjs, which prints ENTRY_READY without a hash-chained receipt. This is not canonical admission evidence.
- S26 process 24412: ThreadLocker is a private local ChatGPT export importer, not a live session recovery or authorization engine.
- Canonical main package.json (blob 4f36348d3e831e066b8783256be9b9b2fdbf7238) invokes scripts/hydrate.mjs. Canonical AGENTS.md (blob b39040a61dc7a9f16ae204723ecfd5e2db8ead3d) requires a real entry receipt and signed canonical promotion.

No existing checkout changed. No verified grant found in the inspected local paths; absence in those paths is not proof that no grant exists. PF1-Server was not identified among the connected devices. Neither mobile Beads installation nor hook integration was attempted.

## Selected components
1. Beads — https://github.com/gastownhall/beads (issue graph).
2. Codex — https://github.com/openai/codex (directory instructions).
3. Claude Code — https://github.com/anthropics/claude-code (lifecycle hooks).
Use native interfaces; do not copy proprietary code. Pin and audit exact versions before installation.

## Exact resume action
Obtain the current PF1-Server grant for an isolated checkout and dependency installation on the selected device. Then create a separate clean checkout of verified canonical main without changing existing branches or untracked files. Run the canonical entry with a bounded source and real instance ID, validate the emitted receipt against its schema and hash, then install the pinned Beads version and configure repository-scoped context loading and lifecycle hooks in that isolated environment. Keep execution authorization separate from hydration. Do not use old ENTRY_READY text as proof.

Acceptance: fresh-session recovery of an open test issue; correct directory/revision and hash-chained entry receipt; rejection of missing/invalid entry; no modification to legacy checkouts; actual evidence and independently verified result. Keep issue open until these pass.
