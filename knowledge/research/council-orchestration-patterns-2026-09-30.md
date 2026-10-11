# Council Orchestration and Phone Sharing — donor scan
Reviewed 2026-09-30. Sources are upstream project/product pages; Android behavior remains unqualified unless marked tested.
## Open-source orchestration candidates
| Candidate | What its upstream description says | Fit | Gate |
| --- | --- | --- | --- |
| [ryderderder/orchestrator](https://github.com/ryderderder/orchestrator) | Official provider CLIs (Claude, Codex, Grok, Gemini/Antigravity), tmux teammates, quota-aware routing, Git worktree isolation. Requirements list macOS/Linux, tmux and Python 3.11+. | Closest to authenticated subscription CLI Council and separate role sessions. | Strong first cloud-host candidate; test Termux/Android and inspect license/security before install. |
| [agent-tools-org/ai-dispatch](https://github.com/agent-tools-org/ai-dispatch) | Multi-CLI dispatcher with Codex, Gemini, OpenCode, Cursor and custom agents; has worktree escape detection. | Useful provider adapter and safe worktree dispatch model. | Confirm exact provider coverage, session persistence, license, Android. |
| [gitpcl/openorchestrator](https://github.com/gitpcl/openorchestrator) | Worktree-based parallel agent workflows, multiple CLI backends and custom tool registration. | Good workspace isolation reference. | Not yet tested on Termux; compare role/relay semantics. |
| [daintreehq/daintree](https://github.com/daintreehq/daintree) | Desktop delegation UI across Claude, Gemini, Codex and many other agents; broadcast prompts and inspect worktrees. | Rich cockpit donor for a later desktop/Council control plane. | Electron desktop, not the phone-first runtime. |
| [OpenAI Codex plugins/hooks](https://developers.openai.com/codex/) and [Claude Code hooks](https://docs.anthropic.com/en/docs/claude-code/hooks) | Native lifecycle hook points can inject verified repo context at session start. | Use native host hooks before adding an orchestrator dependency. | Claude SessionStart proven on S26; Codex plugin enabled, runtime context test pending sign-in. |
## Phone files and remote work
| Project | Useful role | Observed limit |
| --- | --- | --- |
| [Syncthing](https://github.com/syncthing/syncthing) | Encrypted peer-to-peer artifact replication and device/folder status. Termux 2.1.5 paired Alpha and Beta; 4 files verified in sync. | Background survival across Android sleep/reboot is pending. Keep scope to exchange artifacts. |
| [Syncthing-Fork Android](https://github.com/Catfriend1/syncthing-android) | Android wrapper with battery/background controls and Storage Access Framework integration. | Separate app; not installed. Termux daemon currently works for the proof loop. |
| [MonkeySSH](https://github.com/depollsoft/MonkeySSH) | Android SSH/SFTP client, terminal and tmux/MonkeyMux remote workspace UI. | Installed on both, but no host/key connection configured. It is a remote client, not a sync service. |
| Git worktrees | Separate checked-out directories and branches with shared object database. | Good coding-worker separation, not an OS/container permission boundary. |
## Implemented sequence
1. Baseline hydration scripts + Codex and Claude SessionStart adapters.
2. Direct cold-start PASS inside repo and fail-closed BLOCKED outside.
3. Syncthing peer/folder setup on Alpha and Beta.
4. Alpha task-envelope ping -> Beta watcher ACK -> receipt synced back.
5. Next: test daemon survival and Android boot/button trigger; then qualify authenticated providers and multi-member relay.


## Alpha/Termux qualification update — 2026-09-30
Pinned upstream `ryderderder/orchestrator` at `5bc35eb1432dafe2f49faaf80a900c7a2af0c336` (MIT). S26 has Python 3.14.6 and tmux 3.7c; invoking the Python source directly works and reports Android as the environment.
The upstream executable's `#!/usr/bin/env python3` shebang fails on Termux because `/usr/bin/env` is absent. No upstream install script, provider CLI installer, config initializer or global integration was run.
Upstream test suite: 446 tests, 19 skipped, 2 failures on Termux. One failure is the already-in-tmux installer path returning 126 from the missing shebang interpreter; the second provider-discovery test expected `locked out` but received `found` in its isolated installer scenario.
`doctor` confirms tmux/Python are usable but reports no config, no statusline wiring, and missing install-source metadata. Providers: Claude locked out, Codex locked out, Grok quiet based on an inferred local-data heuristic, Gemini not installed. `grok models` then explicitly reported “not authenticated”; a no-call route dry-run nevertheless selected Grok. Therefore, never treat the Grok heuristic/route result as Council readiness.
Decision: good source for provider CLI, tmux teammate, worktree, routing and lifecycle patterns. Not accepted as the live Android Council runner until a Termux launcher and strict native-auth gate are verified. No model call was made and no config/provider auth was changed.
