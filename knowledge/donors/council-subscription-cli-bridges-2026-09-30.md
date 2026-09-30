# Council Subscription-CLI Bridge Donors — 2026-09-30

Status: DONOR DECISION / IMPLEMENTATION CANDIDATE
Canonical product spelling: PlatFormula.One
Target: use already-paid, already-authenticated local AI applications/CLIs live and directly. Do not replace them with a developer-API-key farm.

## Requirement

Expose authenticated Council members through machine-callable MCP and/or OpenAI-compatible HTTP while retaining their native subscription/CLI authentication and persistent sessions.

Council targets:
- OpenAI Codex / ChatGPT-side coding agent
- Anthropic Claude Code
- Google Gemini / Antigravity
- xAI Grok
- Ollama/local models

Shared-state goal:
- selected thread/update material can be distributed to included Council members without manual copy/paste;
- members can be explicitly included or excluded per run;
- Baseline remains durable canonical state;
- Logic Lattice remains authorization boundary;
- Evidence Ledger records who did what, when, with what result.

## Primary donors

### superstruct/great.sh
- Repository: https://github.com/superstruct/great.sh
- License: Apache-2.0
- Language: Rust
- Role candidate: smallest unified binary/MCP bridge.
- Qualification target: detect installed authenticated Claude/Codex/Gemini/Grok/Ollama CLIs and expose them without separate developer API keys.
- Do not treat as accepted until target-device build/runtime tests pass.

### Cycl0o0/rAInbow-Code
- Repository: https://github.com/Cycl0o0/rAInbow-Code
- License: AGPL-3.0
- Language: Go
- Repository description explicitly targets Claude Code, OpenAI Codex, Antigravity/Gemini and Grok collaboration on one shared project, with a turn-taking multi-agent relay and MCP bridge.
- Role candidate: Council collaboration/session/relay donor.
- License boundary must be reviewed before code assimilation. Prefer process boundary if needed.

### drewstone/cli-bridge
- Repository: https://github.com/drewstone/cli-bridge
- License: MIT
- Language: TypeScript
- Repository description: expose coding-CLI subscriptions including Claude Code and Codex as one OpenAI-compatible HTTP API with persistent session resume.
- Role candidate: HTTP compatibility plane above authenticated subscription CLIs.

## Existing local-model plane

doublewordai/llmux remains the local inference-server multiplexer. It is not the subscription-agent bridge.

Proposed composition:

paid authenticated CLIs
  -> great.sh-style unified MCP bridge
  -> rAInbow-style Council relay/session semantics
  -> cli-bridge-style OpenAI-compatible HTTP facade where useful
  -> ModelCLAW
  -> Logic Lattice
  -> executor
  -> Evidence Ledger
  -> Baseline

Local inference:
Ollama/llama.cpp/etc -> llmux -> same ModelCLAW capability plane.

## Acceptance gate

1. Pin exact upstream commits/releases and record licenses.
2. Build/test each donor untouched before modification.
3. Verify actual target-device compatibility (S26/Termux aarch64 and Linux where applicable).
4. Detect installed provider binaries; never infer availability.
5. Verify native authentication/session state without extracting or copying secrets.
6. One smoke request per Council member.
7. Verify persistent session/resume where supported.
8. Run one multi-member Council prompt with explicit include/exclude membership.
9. Capture per-member request/result timestamps and transcript/artifact references.
10. Logic Lattice gate for consequential actions.
11. Write ENTRY/EXECUTION/VERIFICATION/EXIT events to Evidence Ledger.
12. Commit configuration/adapters/evidence to Baseline and read back.
13. Only then mark provider/Council path GREEN.

## Current evidence status

- Donor repositories were verified through GitHub on 2026-09-30.
- great.sh: public, Apache-2.0, Rust.
- rAInbow-Code: public, AGPL-3.0, Go; repository metadata explicitly describes Claude/Codex/Antigravity-Gemini/Grok collaboration and MCP bridge.
- cli-bridge: public, MIT, TypeScript; repository metadata explicitly describes subscription-CLI to OpenAI-compatible HTTP bridging with persistent session resume.
- S26 execution remains BLOCKED at the remote executor transport in the current ChatGPT path; no target-device installation or smoke test is claimed from this record.
- llmux 2.4.0 was previously recorded as installed on both AlphaBetaDroids; operational model-switching still requires a fresh verified smoke test.

## Next implementation gate

Restore executable S26 transport -> inspect installed CLI binaries/auth state -> pin donor revisions -> build/test donor(s) untouched -> individual provider smoke tests -> Council relay test -> ledger receipts -> Baseline commit/read-back -> Vercel Gateway page/tab.
