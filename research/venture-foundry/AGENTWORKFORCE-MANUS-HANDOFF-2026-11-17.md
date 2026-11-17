# AgentWorkforce → Manus execution handoff

Date: 2026-11-17
Owner: PlatFormula.One
Canonical source: https://agentrelay.com/open-source
Repository organization: https://github.com/AgentWorkforce

## Objective
Build an evidence-backed, dual-device multi-model collaboration stack for PlatFormula.One. Integrate upstream open-source components as licensed dependencies, not as implied partnerships. Separate messaging, authority, execution and proof.

## Source inventory
The source page states **33 projects** but its rendered listing currently exposes **33 named entries**. Do not invent the missing items. Reconcile against GitHub organization API and source page before treating inventory as exhaustive.

### Core platform (6 visible)
- https://github.com/AgentWorkforce/relay
- https://github.com/AgentWorkforce/relaycast
- https://github.com/AgentWorkforce/relayfile
- https://github.com/AgentWorkforce/relayauth
- https://github.com/AgentWorkforce/relaycron
- https://github.com/AgentWorkforce/relayhistory

### Tools (7 visible)
- https://github.com/AgentWorkforce/flows
- https://github.com/AgentWorkforce/trajectories
- https://github.com/AgentWorkforce/sandbox
- https://github.com/AgentWorkforce/burn
- https://github.com/AgentWorkforce/rust-oleum
- https://github.com/AgentWorkforce/collab-bench
- https://github.com/AgentWorkforce/software-garden

### Agents and skills (5 visible)
- https://github.com/AgentWorkforce/agents
- https://github.com/AgentWorkforce/skills
- https://github.com/AgentWorkforce/workforce
- https://github.com/AgentWorkforce/ricky
- https://github.com/AgentWorkforce/proactive

### Integrations and protocols (9 visible)
- https://github.com/AgentWorkforce/c2a
- https://github.com/AgentWorkforce/agent-tool-spec
- https://github.com/AgentWorkforce/relayfile-adapters
- https://github.com/AgentWorkforce/relayfile-providers
- https://github.com/AgentWorkforce/agent-relay-openclaw
- https://github.com/AgentWorkforce/agent-relay-acp-bridge
- https://github.com/AgentWorkforce/herdr-relay-bridge
- https://github.com/AgentWorkforce/n8n-nodes-relayfile
- https://github.com/AgentWorkforce/helm-charts

### Examples and demos (6 visible)
- https://github.com/AgentWorkforce/flows-cookbook
- https://github.com/AgentWorkforce/swarm-patterns
- https://github.com/AgentWorkforce/relay-cross-framework-demo
- https://github.com/AgentWorkforce/software-garden-demo
- https://github.com/AgentWorkforce/relay-visualizer
- https://github.com/AgentWorkforce/tic-tac-toe

## Verified execution facts
- Galaxy S25 Ultra model SM-S938U1 reachable through Remote Desktop Commander; S26 not reachable from that endpoint.
- Termux Node v26.13.0, npm 12.2.2; claude, codex, gemini, grok launchers present on S25, not proven active.
- Agent Relay npm install FAILED: onnxruntime-node@1.30.0 EBADPLATFORM; Android unsupported. Do not misreport as installed or force platform bypass.
- Teams OAuth device approval pending; no Cloud token verified. Never include tokens in handoff or commits.
- S25 Termux boot entries: 00-kora-bootstrap, 30-firebridge, 40-platformula-edge. No MobileRun reference found in those scripts. MobileRun Portal startup hypothesis remains unverified.
- Investor briefing standalone Vercel deployment READY and HTTP 200 on overview, technology, architecture, ecosystem, stylesheet: https://pf1-investor-briefing-preview.vercel.app/investors/
- Existing main website repo PR #8: https://github.com/proclean808/platformula-one-live/pull/8 ; original Vite preview failed pnpm build. Do not merge until corrected and reviewed.

## Execution work orders
### P0: Preserve and diagnose
1. Capture inventory of startup mechanisms on both phones: Android app autostart, Accessibility services, device owner/Shizuku privileges, Tasker/MacroDroid/Automate, Termux:Boot, runit, timers, tunnels, and watchdogs. No blind deletion.
2. Identify MobileRun Portal exact package/service and boot setting, capture before/after evidence, disable only confirmed conflicting auto-start hooks with rollback. Never remove vaults, credentials or essential network bridges.
3. Verify S25 and S26 separately: device model, online status, network, permissions, model CLIs, supervised restarts.
### P1: Relay transport
4. Use documented Agent Relay Teams OAuth device flow with human approval only; verify whoami and workspace. Keep all tokens out of logs and repos.
5. Install official prebuilt desktop only on supported macOS or systemd Linux host, checksum-verified. No cloning/building desktop. Use Cloud/CLI alternatives on Android only if upstream supports Android dependencies; no EBADPLATFORM bypass.
6. Establish two-way Claude ↔ Codex exchange, then add Gemini, Grok, Hermes and other supported adapters one at a time. Verify identity, channel membership, delivery receipts and restart recovery.
7. Enforce Central Sentry grants; never equate message receipt with authorization. Store proof in append-only ledger.
### P2: Website and investors
8. Keep investor microsite live; test mobile navigation, accessibility, routing and actual demos. Fix existing Vite build before merging PR #8. Preserve the production homepage.
9. Publish honest technology inventory: upstream component, license, version, integration state, evidence link. Do not claim YC affiliation or endorsement without proof.
10. Prepare investor brief, 90-second demo script, risk register and evidence-backed roadmap. Do not claim 40 active agents until counted and verified.

## Acceptance gates
- Two devices independently reconnect after a controlled restart.
- Zero duplicate startup managers controlling the same service; rollback documented.
- Two-way relay message delivered with timestamps and independent verification.
- Investor routes HTTP 200 and navigation passes on mobile.
- Every production-ready claim links to test logs/commit/receipt; statuses: PROPOSED, INSTALLED, EXECUTING, VERIFIED, BLOCKED.

## Manus instructions
Implement in small, reversible changes. Produce pull requests and evidence receipts; do not overwrite production or solicit secrets. If direct Manus API access is unavailable, this file is the authoritative copy/paste handoff, not proof of delivery to Manus.
