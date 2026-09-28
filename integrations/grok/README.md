# Grok Build CLI Hydration Station

Status: wrapper committed and tested against a fake `grok` executable. The Grok binary, account login, and model call have not been verified on S26 or S25. The S26 shell connector returns an internal error; the device bridge reports offline.

## Actual CLI and login

Official Grok Build CLI docs: https://docs.x.ai/build/overview ; https://docs.x.ai/build/cli/reference ; https://docs.x.ai/build/cli/headless-scripting . Install only after checking the target host OS and matching its supported binary. The official CLI lists Linux arm64, but this does **not** establish unrooted Android/Termux compatibility. A third-party Termux adaptation exists at https://github.com/Thr45hx/grok-cli-termux-native ; it is not installed or verified here.

After a working binary exists on the target, run `grok --version`, then `grok login --device-auth` in that device's own shell and complete the login flow yourself. `grok inspect --json` in Baseline reveals discovered rules and tools; verify it includes the repo `AGENTS.md`. Do not copy `~/.grok/auth.json` between phones or into the repo. The login session is per CLI environment.

## Bounded entry

Run `python3 scripts/grok-hydration-station.py --prompt 'Inspect S25 receipt evidence and propose the next bounded check'` from a checked-out Baseline. The wrapper invokes `agent-entry.py --agent grok`, which does `git pull --ff-only`, reads the briefing, registered assignment, and addressed mailbox. Only if that succeeds does it invoke the genuine `grok` binary in headless JSON mode with the bounded entry JSON in its prompt. It disables Grok cross-session memory and subagents, requests read-only sandbox mode, and limits the headless turn to one. The model receives **proposal authority only**; an external Lattice grant is still needed to act. Android support of Grok's Linux sandbox is unverified. The headless prompt is passed as a CLI argument and may be visible to processes on the same host: keep secrets out of briefing and task text.

Tests: `python3 -m unittest discover -s scripts -p 'test_grok_hydration_station.py' -v`. Local fixture results: good entry reaches fake binary, failed entry and wrong agent block before launch. No real Grok authentication or model call was made.

## Silo boundaries

Each CLI has its own login and conversation. The **Baseline repository** is the shared durable state; `state/assignments.json` scopes Grok to peer transport verification. Existing `AGENTS.md` and duty policy govern all agents. A user's signed-in Grok mobile app and a separate Grok Build CLI login are not assumed to be the same execution session. ACP binary transport is documented as `grok agent stdio` (JSON-RPC); integration with a live device remains a separate acceptance gate.
