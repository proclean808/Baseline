# Project context entry point

Read this file at the beginning of Baseline and PlatFormula.ONE work. It is a **navigation index**, not a substitute for current repository state or an authority grant. Read the cited source before asserting a fact; keep proposals, executions, and verified outcomes separate. Follow `AGENTS.md` and `protocols/COUNCIL_ENTRY_EXIT.md`.

## Current continuation — 2026-10-11

Canonical project spelling: PlatFormula.One. This work branch resumes the existing Council bootstrap,
ThreadLocker importer, executable continuity harness, and Council entry implementation; it is an
unsigned integration proposal. Main-branch admission still requires the policy's SignedReceipt.
Read the newest dated service summary through `node scripts/hydrate.mjs --format=brief` first.
`docs/work-resume.md` records the integration sources and phone deployment gates.
Both phone remote agents were offline during this Work session. Historical phone states below
are source reports, not a current device audit. Paths in the older evidence map that are absent
from this checkout are pointers to historical work, not installed features.

## Repo routing

- `proclean808/Baseline` (private): governed control-plane and reusable local-first monorepo. It does not replace product repositories.
- `proclean808/PlatFormula-One-v2`: product build source recorded in the September 19 ThreadLocker bundle. Recheck branch, commit, and deployment before editing.
- `proclean808/open-volo-v2`: reported Vercel Autopilot project. Its relationship to the product build source needs fresh verification.
- Phone-side `~/Platformula` is a separate Termux checkout. On 2026-09-27 the S26 Ultra (`SM-S948U1`) was reachable through Desktop Commander and `~/Baseline` was cloned there on `codex/threadlocker-export-import`; check connectivity and checkout again each session. The S25 was not connected.

## Current invariants

- Logic Lattice: models propose; a separate authority authorizes; an executor acts; evidence and verification precede canonical state.
- Session, work thread, execution context, and canonical state are different objects.
- Record whether a result was OBSERVED, PROPOSED, AUTHORIZED, EXECUTED, or VERIFIED; no status is inferred from a chat response.
- Device roles: S26 Ultra operator; S25 Ultra keeper. Device connectivity, tools, and permissions must be checked on the devices for each run.
- ThreadLocker: preserve raw conversation graph and provenance; normalize into an index; keep full account exports private and out of Git.

## Thread export state (snapshot 2026-09-27)

- `scripts/import_chatgpt_export.py` accepts an official ChatGPT export ZIP or `conversations.json` and emits local JSONL, preserving parent IDs and content structures. Run with `python3 scripts/import_chatgpt_export.py "$HOME/storage/downloads/chatgpt-export.zip" --output ./private/threadlocker/messages.jsonl`.
- The script does not fetch account history or other providers. No official account export ZIP was available in the September 27 intake; the available archive consisted of project handoffs and compiled text, not a complete account transcript.
- The intake report identifies expired ChatGPT export links and Google Takeout initiation messages; it does not prove that an export was downloaded. A fresh ZIP must be supplied for account-wide ingestion.
- Prior compiled outputs reside in the operator's private intake; never copy raw messages, access links, secrets, or token-bearing URLs into this repository.

## Work at entry

1. Read `AGENTS.md`, this file, and the relevant package contract. State source and freshness for material claims.
2. Check the target repo and branch, worktree status, tests, and the latest intake manifest. Do not reconstruct missing history from memory.
3. For thread work, ingest the supplied export locally and reconcile source SHA-256, conversation count, and message count before deduplication.
4. Produce an egress record: changed paths, tests, receipts, retained artifacts, and unresolved gaps.

## Evidence map

- `docs/threadlocker-import.md`: importer usage and format limits.
- `docs/android-entry.md`: S26/S25 Termux boot entry, wake lock, sensor checks, and Android trigger limits.
- `apps/droid-tap/README.md`: 0TapDance NFC contact handshake and foreground S26 microphone to S25 speaker prototype; device test pending.
- `docs/mirror-handshake.md`: two-phone TCP text exchange with mutual shared-code challenge and matching session receipts; NFC handoff still separate.
- `scripts/install-claude-termux.sh`: pinned official Termux Claude Code installation, account login, and Desktop Commander MCP registration. The S26 reported CLI `2.1.112` and MCP Connected on 2026-09-27; OAuth sign-in was initiated and remains unverified. Run the script on the S25 after peer tap. The NFC debug APK built in Actions run `36341043518`; installation and physical tap are still untested.
- `docs/phone-bootstrap-order.md`: observed states and the ordered tap, CLI, identity, context, export collection flow.
- `tests/threadlocker.test.mjs`: fixture based smoke validation.
- `protocols/COUNCIL_ENTRY_EXIT.md`: bounded council admission and egress.
- September 27 account export inventory in the operator intake: source of export availability claims. This report is outside this Git repository; request it if unavailable in a new runtime.
