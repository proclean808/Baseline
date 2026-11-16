# PlatFormula.One — Pitch / Mobile / Founder donor intake
Date: 2026-11-15
Status: SOURCE INVENTORY; not installed or integrated.
Canonical repository: proclean808/Baseline. This file is a durable capture point, not evidence of working deployments.

## 01 Interactive pitch experience (P0)
- Existing implementation: https://github.com/proclean808/founder-engine — src/pitch.ts, public/pitch.html, src/access.ts, src/studio.ts. Preserve evidence-bound founder/co-CTO/co-CFO roles, access controls and investor session model. Verify production before claiming readiness.
- Pitch.com connector: https://claude.com/marketplace/connectors/pitch — candidate for investor distribution and analytics; validate connector scope before adopting.
- Pitching-skill: https://github.com/auaii/Pitching-skill — candidate deck export only; not the interactive runtime.
- Deck Builder: https://github.com/bvwill/deck-builder — candidate HTML navigation/rendering donor; evaluate license and runtime.
- Internal ChatGPT skill: skills://plugins/investment-banking/pitch-deck-builder/skill.md — inspected; provides evidence register, page planning, source labels, QC handoff; NOT an interactive presenter.
- Internal ChatGPT skill: skills://plugins/investment-banking/ib-deck-qc — candidate source/number QA.
- Canva and Google Slides connectors: optional export channels, not the core experience.
- HeyGen: optional avatar rendering; requires rights, cost and latency evaluation.
Acceptance: live audience question -> correct presenter -> cited answer; investor-specific ordering with immutable facts; authorized access boundaries; interaction and audit receipts. Static slides alone FAIL.

## 02 Mobile app design and build (P1)
- Anthropic Directory Mobile Design v0.3.1 (user-provided directory description): self-contained HTML/CSS design tokens, component catalogue, inspector, Copy-as-Prompt, two-screen concept; greenfield-only. Exact source/install mechanism not verified.
- Appllama: https://appllama.io — mobile UI reference research; license, subscription and MCP scope to verify.
- OpenCyvis: https://github.com/opencyvis/opencyvis-phone — Android agent upstream; Shizuku pathway to verify.
- OpenCyclone: https://github.com/Exorust/opencyclone — independent Android agent fork; do not confuse with proprietary Cyclon.
- Cyclon: https://cyclon.ai — proprietary YC AI phone, competitor reference; not installable Galaxy source.
- Existing Termux/Shizuku/DroidVNC-NG/Desktop Commander on S25/S26: inventory and target identity before writes.
Acceptance: verified S26 device identity, reversible screen action, visible screenshot receipt, no duplicate installation.

## 03 Founder venture operating methods (P1)
- Founder OS: https://github.com/impactbrussels/FounderOS — user-reported Anthropic Directory v0.2.0, 23 skills, 3 commands; inspect exact source/licenses before adoption.
- Internal investment-banking skills: company-tearsheet, buyer-investor-list, pitch-deck-builder, ib-deck-qc, capital-markets-issuance; map to accelerator modules only where relevant.
Acceptance: a founder evidence record flows into interactive pitch, investor session, Q&A, follow-up, and audit trail; no fabricated figures.

## 04 Cross-model orchestration (P0)
- Existing experimental relay: integrations/claude-chatgpt-relay/{relay.mjs,client.mjs,smoke-test.mjs}; smoke test committed but execution not yet verified.
- Operator instructions: skills/platformula-operator/SKILL.md; committed, not installed in Claude.
- Required: authenticated two-way MCP bridge, durable queue, explicit authorization, independent verification. Shared connector access alone is not direct model-to-model messaging.

## Priority and disposition
P0: extend EXISTING founder-engine interactive pitch; verify runtime and S26 device.
P1: extract reusable design system and founder methodology, preserving attribution.
P2: deck export / investor analytics / optional avatars.
DO NOT: create another disconnected slide-deck MVP, treat source inventory as installed software, or install proprietary Cyclon as an APK.
