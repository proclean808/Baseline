# Council Bridge Donors and S26 Qualification — 2026-09-30

Status: implementation in progress; Council is NOT GREEN.
Canonical product spelling: PlatFormula.One.
Canonical state: `proclean808/Baseline`.
Policy: use paid subscription CLIs and native authentication where supported. Do not substitute a developer API-key farm.

## Requirement

Expose the user's authenticated Council CLIs through machine-callable MCP and/or HTTP while preserving native auth and supported session continuity:

- OpenAI Codex / ChatGPT plan
- Anthropic Claude Code subscription
- Google Antigravity/Gemini
- xAI Grok
- Ollama/local models

Shared state must be explicit per run (include/exclude), with Baseline canonical, Logic Lattice governing consequential actions, and Evidence Ledger recording observations and outcomes.

## Donor qualification

### Lykhoyda/ask-llm — selected MCP bridge candidate

- Repository: https://github.com/Lykhoyda/ask-llm
- Release installed on S26: `@ask-llm/mcp@1.1.0`, released 2026-09-29
- License: MIT
- Upstream package requires Node.js >=24 and routes to local provider CLIs, Antigravity, and Ollama.
- S26 has Node v24.18.0. The pinned package installed successfully (96 packages).
- Target test: the Node entrypoint initialized as MCP v1.1.0 and returned `tools/list`; tools include `ask-llm`, `multi-llm`, `ping`, `get-usage-stats`, and `diagnose`.
- Android adaptation: npm's generated executable fails because Termux lacks `/usr/bin/env`; a dedicated `ask-llm-termux` wrapper now invokes the Node entrypoint by absolute Termux paths. `ask-llm-termux doctor --json` exits 0 and detects Codex, Claude, Grok, and Ollama. MCP startup/tool discovery passed separately.
- Upstream prerequisites list Linux/macOS; Android is not listed as a supported host. Treat the observed MCP initialization as a compatibility proof, not a vendor support claim.
- The release changelog advertises `doctor --live`, but the installed v1.1.0 CLI returned `unknown_argument`. Do not rely on that flag without an upstream fix/release.

### superstruct/great.sh — bridge confirmed, unsuitable for paid-subscription-only composition

- Repository: https://github.com/superstruct/great.sh
- License: Apache-2.0; Rust.
- It is a real multi-backend MCP bridge for Gemini, Codex, Claude, Grok, and Ollama.
- Its README's backend diagram specifies API keys for Gemini, Codex, and Grok, while Claude uses login and Ollama is local. That does not meet the no-developer-key requirement for the paid frontier members. Do not select it for this composition without verified subscription-auth support.

### Cycl0o0/rAInbow-Code — relay candidate, not installed

- Repository: https://github.com/Cycl0o0/rAInbow-Code
- License: AGPL-3.0.
- The repository describes Claude Code, Codex, Antigravity/Gemini, and Grok collaboration, a turn-taking relay, shared project workspace, and MCP tools.
- No S26 build/runtime qualification has been performed. Review AGPL boundaries before assimilation; retain a process boundary if evaluated.

### drewstone/cli-bridge — HTTP candidate, not installed

- Repository: https://github.com/drewstone/cli-bridge
- License: MIT.
- Candidate for an OpenAI-compatible HTTP facade over coding CLIs. No S26 build/runtime qualification has been performed.

## S26 execution and provider evidence

Target identified by `getprop ro.product.model`: `SM-S948U1`. The Remote Desktop Commander Termux executor is reachable (pong at 2026-09-30T11:41:07.812Z). The account link's display label did not match the observed device model.

Observed before new installation:

| Member | Installed | Authenticated / live status |
|---|---|---|
| Claude Code | Yes, 2.1.112 | `claude auth status`: logged out. Subscription login opened the browser flow and is waiting for account-owner approval. |
| Codex | Yes, `codex-cli 0.156.1` | Pinned Termux build `@mmmbuto/codex-cli-termux@0.156.1-termux.1` installed and version-checked. `codex login --device-auth` is waiting for account-owner approval; native status reports not logged in. |
| Grok | Grok Build CLI present | Auth unknown. One bridge call exited 1 and was classified as a safety/usage refusal. Device-code login failed DNS lookup to `auth.x.ai`; no authentication claim. |
| Antigravity/Gemini | No `agy` or `gemini` binary | Google's official CLI installation docs list macOS, Linux, and Windows; Android/Termux is not listed. Compatibility is unverified. Ask LLM's upstream docs state Gemini CLI is enterprise-seat-only since 2026-06-18; consumer AI Pro/Ultra should use Antigravity where supported. |
| Ollama | Yes, 0.31.1 | Server started on loopback; `qwen3.5:4b` is installed. Raw API returned an empty final response after 16 thinking tokens (114.65 seconds evaluation, about 0.14 tokens/sec). Ask LLM MCP call timed out at 180 seconds. Not accepted for an interactive Council turn on this S26 CPU path. |

The Ask LLM MCP server initialized successfully. That proves transport startup and tool discovery only; it does not prove provider auth or Council relay acceptance.

## Acceptance gates

1. Pin donor release/commit and record license and package integrity.
2. Build/install untouched upstream donor and record target-device compatibility.
3. Detect each provider executable and inspect auth status without reading or copying secrets.
4. Run one bounded smoke call per authenticated member.
5. Verify persistent session/resume where supported.
6. Run multi-member relay with explicit include/exclude membership and capture every member result.
7. Verify latency and usable response content, not just process exit code.
8. Store ENTRY, DISCOVERY, EXECUTION, VERIFICATION, COMMIT, and EXIT events in the Evidence Ledger.
9. Commit configuration and evidence to Baseline and read back the exact blob/commit.
10. Only then mark Council GREEN and proceed to the PlatFormula.One Vercel Gateway tab.

## Current gate

- S26 execution: PASS.
- Ask LLM MCP process startup/tool discovery: PASS; Termux wrapper and doctor: PASS; host registration and authenticated calls: pending.
- Claude: BLOCKED pending account-owner browser approval.
- Codex: installed/version-checked; device login pending owner approval; authenticated smoke pending.
- Grok: BLOCKED by auth endpoint DNS failure; authenticated smoke not proven.
- Google: BLOCKED pending an Android-compatible authenticated CLI; do not treat enterprise Gemini CLI as the user's consumer subscription.
- Ollama: BLOCKED for interactive S26 Council use by observed CPU latency and empty capped response.
- Multi-member Council relay: NOT RUN; no authenticated quorum.
- Vercel Gateway implementation: not started because the preceding Council gate is not green.

## Evidence

Detailed machine events for this execution are in `evidence/ledger/events/2026/09/2026-09-30.jsonl`. The original donor repository references remain links above; current S26 results supersede any earlier note that S26 transport was still unavailable.
