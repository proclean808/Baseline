# PlatFormula.One — Recovered Intelligence Register

**Captured:** 2026-09-30  
**Purpose:** durable recovery of project intelligence that existed in conversations, files, experiments, and research but was not reliably present in Baseline.

> This register is evidence-oriented. "Known", "candidate", "donor", and "unverified" are deliberately distinct. Nothing becomes canonical merely because it appears here.

## Canonical invariants

- Canonical product spelling: **PlatFormula.One**.
- `MODEL SESSION != WORK THREAD != EXECUTION CONTEXT != CANONICAL STATE`.
- `OBSERVED != PROPOSED != AUTHORIZED != EXECUTED != VERIFIED != COMMITTED`.
- Models propose → **Logic Lattice** authorizes → executor commits → evidence ledger proves.
- Acceptance gate: `BASELINE -> CHANGE -> STATIC VALIDATION -> SMOKE -> TARGET RUNTIME -> DIAGNOSTICS -> FIX -> RETEST -> EVIDENCE -> SHIP/BLOCKED/FAIL`.
- `DISCOVERABLE != INGESTED != TRUSTED != AUTHORIZED != CANONICAL`.
- Trading: `STALE DATA = NO TRADE`; `ORDER UNKNOWN = NO NEW TRADE`; `NO COST-ADJUSTED EDGE = CASH`.

## Baseline control plane

Baseline is the durable chassis/state substrate. Reactive Central Sentry performs correlation/admission, not policy. Logic Lattice is the sole grant/policy authority. Execution and verification remain separate. Evidence Ledger stores receipts. Protocol Kernel work still requires typed Grant, SignedReceipt, CanonicalPatch/state model, replay/recovery, pause/effect-unknown lifecycle, and BUILD_MANIFEST.

Recovered component map:
- Baseline — chassis and canonical state substrate.
- Logic Lattice — authorization and policy.
- Reactive Central Sentry — admission/correlation.
- FabricPAL — program-aided proposal/deterministic execution pattern.
- ProPAL — persistent product harness around interchangeable models.
- FireDrive/LANCE — bounded execution routing.
- BetaDroid/Verifier — independent verification/commit gate.
- Evidence Ledger — append-only evidence and receipts.
- BlackWing — conversational cockpit; preserve shell/MCP/voice/WebRTC scaffolding, demote unrelated vault rehearsal.
- Browser Bridge — shared browser plane.
- Council — bounded multi-model reasoning.

## Hydration — immediate prerequisite

Fixed execution order: **HYDRATE → prove hydration → VOICE → prove voice → THREAD EXPORT → prove export → remaining stack**.

Primary hydration donor: `nicknisi/sessions`.
Target Claude Code startup:
1. SessionStart.
2. repo-scoped sessions context.
3. CLAUDE.md / agent instructions.
4. canonical architecture.
5. registry/state.
6. git branch/status/history.
7. latest evidence receipt.
8. emit Hydration Receipt.
9. agent READY only after receipt.

Hydration receipt fields: repo, identity, canonical rules, state, history, branch, evidence. New repo/no history must inject nothing rather than fabricate continuity.

Potential supporting donor: Everything Claude Code / ECC for automatic memory save/load, summaries, recovery, and verification. Do not complicate first gate until `sessions` is proven.

## Thread continuity / recovery

ThreadLocker / ThreadSnake is the export-ingestion layer:
`providers -> RAW VAULT -> normalizer -> Universal Thread IR -> provenance/freshness/dedupe -> scoped retrieval -> Logic Lattice admission -> Baseline`.

Providers targeted: ChatGPT, Claude, Gemini, Grok, Perplexity (and compatible exporters).

Donors:
- RevivalStack `ai-chat-exporter` v3.1.0 — Markdown/JSON, selective export, outline/search.
- `pinguarmy/ai-chat-exporter` — bulk export, provider API where available, DOM fallback, scheduled export/folder organization.
- `sisodiabhumca/ai-exporter` — project/bulk export patterns.
- Thread Keeper — local MCP/SQLite threads/search/briefs/signaling donor; audit/pin and disable updater before trust.

Required property: raw source preservation + versioned normalized IR + immutable provenance. Cross-provider durable search and one canonical repository remain acceptance items, not assumed facts.

## ConnectorCLAW

**ConnectorCLAW** is the universal capability abstraction across channels. It must not rebuild commodity connector inventories.

Canonical path:
`intent -> ConnectorCLAW -> capability registry -> ModelCLAW -> Logic Lattice -> executor -> evidence receipt`.

Normalize equivalent operations independent of transport/provider, e.g. `mail.search/read/reply/send`, `calendar.*`, `repo.*`, `browser.*`, `device.*`, `files.*`, `crm.*`, `finance.*`, `telephony.*`.

Donor/prior-art candidates to qualify rather than blindly adopt:
- Arcade — MCP gateway/federation/auth/governance.
- Nango — integration/auth/runtime connector chassis.
- Composio — agent-facing app/tool/auth layer.
- Pipedream — broad long-tail integration/action inventory.
- StackOne Tool Gateway — universal enterprise MCP/action gateway.
- Docker MCP Gateway — MCP federation/isolation/secrets/logging.
- `domdomegg/mcp-aggregator` — many MCP servers behind one endpoint.

PlatFormula.One delta: capability equivalence, identity-aware route selection, cross-channel failover, Logic Lattice authorization, deterministic verification, and canonical evidence receipts.

GPT-PluginCLAW is an adapter under ConnectorCLAW for ChatGPT plugin/connected-app capabilities, not the universal layer.

Reference transaction proven in ChatGPT on 2026-09-30: three Gmail identities were visible; correct mailbox was resolved by searching; exact OpenAI sales thread was read; reply was sent in-thread; Gmail returned message ID + thread ID + SENT. Preserve this pattern as `discover -> resolve identity -> read -> authorize -> execute -> verify -> receipt`.

## ModelCLAW / Modelplexer / llmux

Hierarchy:
`CommandDroid -> ModelCLAW -> Modelplexer -> llmux -> local/cloud models -> Logic Lattice -> PhoneCLAW/AppFunctions/MCP/executors`.

- ModelCLAW — model/agent capability control layer.
- GatlinCLAW/Gatlin mode — parallel model firing/reconciliation.
- Modelplexer (`distribute-dev/modelplexer`) — Apache-2.0 Go donor; workflows/plugins/orchestration.
- llmux 2.4.0 — installed/proven previously on S26 and S25; inspect current config schema before wiring.
- Unit of multiplexing should evolve from "LLM" to **agent capability**.

Modelplexer mission: preserve upstream, baseline build/test unchanged, then add llmux-compatible provider, smallest MCP integration, A2A discovery/delegation behind clean interface, capability metadata, and Logic Lattice proposal boundary. Smoke Termux aarch64 and Linux workstation.

## AlphaBetaDroids / device execution

- AlphaDroid: S26 Ultra — foreground operator, voice/admission/UI.
- BetaDroid: S25 Ultra — scoped peer execution, keeper/witness, independent verification/evidence/failover.
- PhoneCLAW — native device-control capability layer.
- CommandDroid — user-facing Android assistant shell.
- LANCE routes bounded jobs through PhoneCLAW native / Automate / Termux / Accessibility / optional Shizuku adapters.
- Android AppFunctions and OEM assistant capabilities are privileged backends; do not modify/hijack proprietary Gemini/Bixby APKs.
- A2A = who collaborates; MCP = tools; Modelplexer = composition; llmux = inference routing; Logic Lattice = authority.
- Pairing design: QR bootstrap + ephemeral challenge, capability exchange, encrypted logical peer session; multiple physical transports map to one logical session; dedupe by peer/session/sequence/path/TTL.
- Preferred path negotiation: Wi-Fi Direct → LAN/Wi-Fi → hotspot → Bluetooth → Internet relay.
- Human-interface plane: Samsung Multi Control/Flow/Smart View. Machine-control plane: PhoneCLAW/Desktop Commander/ADB/Accessibility.

Physical APK/device-route/Core-8 acceptance remains unverified unless fresh evidence exists.

## Voice

After hydration passes, qualify `caiovicentino/claude-call` as primary donor for voice attached to actual Claude Code sessions/repositories: local whisper.cpp STT, TTS, wake/open-mic, resume, doctor test.

Android/Termux is not an upstream documented target; PortAudio/mic path likely needs adaptation. Do not use dangerous permission-skipping. Voice produces intent; Logic Lattice remains authorization boundary.

Acceptance: `doctor` plus one actual spoken Claude Code round trip.

## Splicer

Splicer is a governed integration compiler, not ad-hoc glue:
`Source -> Destination -> Intended Result -> Capability Manifest + MCP/API adapters + mappings + policy + contract tests + evidence`.

Common bus:
`Donor -> Splicer -> Manifest -> Logic Lattice -> Agent -> Executor -> Verification -> Ledger`.

## Trading control plane

`Sector Swarm -> TradeProposal/OrderIntent -> Logic Lattice -> Battle Station human approval -> AuthorizationReceipt -> Alpaca MCP adapter -> PAPER broker -> ExecutionResult/Evidence`.

Checks: freshness, buying power, position/risk limits, duplicate order, cost-adjusted edge, session policy.

Donors:
- `huygiatrng/AlpacaTradingAgent` — LangGraph analyst/trader/risk/checkpoint patterns.
- Vivid Alpaca — design/showcase donor only; full runnable implementation is private.
- official `alpacahq/alpaca-mcp-server` preferred for qualification against third-party alternatives.
- third-party `tedlikeskix` Alpaca MCP can be compared, but raw broker writes must never be exposed directly to unconstrained models.

Paper-only first. Existing schema family includes MarketEvent, TriggerEnvelope, CapabilitySnapshot, OrderIntent, AuthorizationReceipt.

## Evaluation / regression discipline

Recovered Sep 28–29 evaluation decisions:
- Record sessions and manually label pass/fail to establish quality bar.
- Cluster failures and turn deterministic failures into code evaluators.
- Replay cohorts after every change.
- Prefer deterministic code checks over LLM judges.
- Evaluators return unresolved for nonterminal sessions.
- Test contracts/semantics, not brittle exact tool sequences.
- Define baseline/pass criteria/cost/latency before changes.
- Side-effecting live tools require mocks in replay.
- Replay policies distinguish history/static/passthrough/LLM; complete baselines fail on cache misses.

Kitaru donor pattern: control plane + isolated Docker/Modal workers + MCP/skills for coding agents; cache tool outputs while rerunning current code.

## Other recovered donor/architecture decisions

- 4A: Apache-2.0 candidate substrate; qualify before assimilation.
- Sonata: study only unless license permits copying.
- PokeClaw/ClosePaw/PhoneHarness/AutoClaw/Coze/DroidClaw: donor mix for local inference/task harness, Android chassis, side-effect verification, resumable event contracts, editable workflows, recovery heuristics. No donor was known to provide the full cryptographically-bound Android postcondition evidence requirement.
- Sourcebot: cross-repo indexing donor for Baseline ingestion.
- Nx monorepo + provenance registry + adapters for Vercel/GitHub/Termux/PhoneCLAW/Hermes/MCP/browser.
- GPT Engineer: archived MIT donor for curated-stack/intake flow, not a live strategic dependency.
- Suborbital: dormant Wasm execution/orchestration donor; useful concepts include Runnable/Directive/Grav/Atmo and Wasm isolation, not a live dependency.
- OpenClaw Hub / ClawRouter / CloudClaw research: donor patterns for routing, health/fallback, MCP/workflows/recoverability; do not install blindly.
- Moltbook/agent-network concepts belong at external discovery/network layer; Baseline owns state, Logic Lattice authority, Modelplexer orchestration, llmux model switching.

## Recovery backlog

This file is the first sweep, not proof that all month-long intelligence has been recovered. Continue mining conversations/files/connectors into small provenance-bearing records. For each recovered item record:
- source/date,
- exact name/repo/version,
- decision status: observed / candidate / donor / accepted / rejected / canonical,
- license,
- owner/component,
- acceptance test,
- supersedes/superseded-by,
- evidence links/receipts.

Never silently promote recovered conversation claims to canonical implementation state.
