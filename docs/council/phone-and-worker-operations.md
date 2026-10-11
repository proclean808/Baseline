# Council Phone and Worker Operations
Canonical repository: `proclean808/Baseline`. Evidence Ledger clock: UTC.
Alpha is the S26 Ultra (SM-S948U1); Beta is the S25 Ultra (SM-S938U1), both Android 16.
## Fresh-session hydration
Baseline Duty is installed and enabled as a Codex local plugin on Alpha. Its SessionStart hook validates the current checkout and ledger, then injects branch/commit/digests, policy, latest ledger state and bounded donor/recovery context.
Claude Code uses a repo-scoped SessionStart hook in `.claude/settings.json`.
Direct hook payload tests pass: Codex 5,819 characters and Claude 5,836. Both block with `continue:false` outside a Baseline checkout. Claude host invocation is verified: `claude --init-only` logs SessionStart success and the context.
Codex plugin install and enabled state pass. A headless Codex request returned 401 because the CLI is signed out, so Codex host-injected context remains unverified. No model call passed.
Hydration grants no execution authority. Every write still needs an action-specific grant and verify/commit evidence.
## Separate worker workspaces
`node scripts/worker-workspace.mjs <worker-id> [base-ref]` creates a distinct Git worktree at `../workers/<worker-id>` and branch `worker/<worker-id>`; duplicate IDs are refused.
Start with `codex-integrator`, `claude-reviewer`, `gemini-researcher`, `grok-critic`, and `perplexity-researcher`. Provisioning creates workspaces only; it does not install/authenticate providers.
Worktrees isolate working files and branches while sharing Git objects. They are not OS security boundaries. Never copy provider credentials. The integrator accepts only verified worker commits.
## Alpha/Beta shared files and trigger loop
Both phones run Syncthing 2.1.5 from Termux repositories. The folder ID is `pf1-council-artifacts`, rooted at `~/storage/shared/PlatFormula-Council`. It contains exchange artifacts only; never sync live `.git` directories, OAuth/API credentials or private app data.
The peer connection uses authenticated Syncthing device identity and TLS. Each side reported the same tree, idle state, zero errors, zero pending files and 6/6 files in sync. Remote Desktop Commander listings on both phones show the same task and receipt files.
The ping-only Node watcher accepts schema version 1 only when target, type `ping`, and `action_grant:none` match. Other types are BLOCKED; it cannot call agents or tools.
Proof 1: Alpha sent `probe-20260930-01` at 12:57:05.075Z. Beta wrote ACK at 12:57:17.080Z; the receipt synced back.
Proof 2 after runit setup: Alpha sent `probe-runit-20260930` at 13:07:54.633Z. Beta wrote ACK at 13:08:48.002Z; Alpha read back the receipt and found both peers still connected with 6/6 files in sync.
Both Syncthing and role-specific watchers are supervised by Termux runit. Alpha's `scripts/install-phone-services.sh alpha <repo-root>` was run and returned both services active. Beta's service run files were installed directly; its ACK proves its watcher was active.
Termux:Widget and Termux:Tasker launch entries exist on Alpha under `~/.shortcuts/tasks/council-start` and `~/.termux/tasker/council-start`. Runit restart checks timed out through Beta's Remote Desktop Commander channel; Alpha's file/index evidence remained healthy.
Android reboot and battery-optimization survival are untested. Neither Termux:Boot nor an Automate/Tasker boot flow has been configured.
## Installed apps and open-source donor scan
Both phones have Termux, MonkeySSH (`xyz.depollsoft.monkeyssh`) and LlamaLab Automate. Alpha has Termux:Widget; Android package listings are restricted across user profiles, so this inventory is incomplete.
MonkeySSH is an SSH/SFTP terminal and remote workspace client, not a two-phone sync service. It is installed but not connected to a host/keys.
See `knowledge/research/council-orchestration-patterns-2026-09-30.md` for upstream links and fit notes. The closest provider-CLI donor is ryderderder/orchestrator (Claude/Codex/Grok/Gemini CLIs, tmux, quota-aware routing and worktrees); it lists macOS/Linux prerequisites and still needs Android qualification.
Perplexity remote MCP uses an API organization; do not assume the Perplexity Pro app subscription covers API calls.
## Council and triggers still pending
Automate/Tasker/AutoVoice call events and other phone triggers are not wired. The verified file event currently supports only harmless pings and receipts. Next, prove Android restart/background behavior, then create a harmless boot/button trigger that starts supervised services.
A task envelope must identify task, source, target role, allowed tools, deadline, evidence requirements and authorization receipt. Events wake workers; they do not grant consequential-action authority.
Provider auth and smoke calls remain incomplete. Council relay is not green. Botcast Arena and the PlatFormula.One Vercel Gateway/site redesign remain later gates.
