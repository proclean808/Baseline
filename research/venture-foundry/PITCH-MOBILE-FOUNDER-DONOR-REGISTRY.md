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


## 05 Venture deal intelligence and diligence — Lab08 Lens (P1)
Source: Anthropic Community Connector description supplied 2026-11-15.
- Product: Lab08 Lens, venture-capital pipeline and due-diligence workspace.
- MCP endpoint: https://api.lens.lab08.com/mcp
- Auth: organizational Lens account and tenant-scoped OAuth. Community connector: Anthropic does not verify or control the developer's tools.
- Read capabilities: companies, owners/stages, evidence, observations, outside-in assessment, tech DD/moat, compliance, dependency graph, meetings/transcripts, files, email, DMs and notes.
- Write/action capabilities: create companies from URL or pitch deck, change stage/lead, upload documents, approve/reject findings, link evidence, launch/poll outside-in DD; per-company agent chat.
- Advertised tools include list_companies, get_company, create_company, list_company_evidence, list_company_dependency_graph, list_company_meeting_transcripts, chat_with_company, check_company_dd_progress, link_evidence.
- Fit: reference design for Founder Engine deal-flow and diligence; use tenant-isolated company dossier + linked claims/evidence + agent answer + deal-stage transitions.
- ChatGPT plugin search: exact Lens connector not found; HubSpot already installed and can serve CRM actions, but does NOT imply Lens-specific DD functionality.
- Disposition: RESEARCH / EVALUATE, NOT CONNECTED, NOT IMPORTED. Avoid copying confidential third-party tenant data. Compare Lens feature surface against existing founder-engine milestone-3 APIs before building.
Acceptance: one authorized test company with stage, owner, document evidence, DD status, cited agent answer, and audit receipt; verify OAuth tenant isolation and revoke behavior. Do not start scans or mutate real deals without authorization.

## 05 Venture deal intelligence and diligence (P1)
- Lab08 Lens (Anthropic Community connector): https://api.lens.lab08.com/mcp — user-supplied connector listing, added August 2026; tenant-scoped OAuth; company records, pipeline stages, deal owners, outside-in scans, evidence/observations, technical DD, moat, compliance, dependency graph, emails/DMs, meeting transcripts, uploaded documents and per-company agent Q&A. Can create companies, change stages, upload evidence and run scans. Community connector is not Anthropic-verified. Requires a Lens account and authorized organizational instance.
- ChatGPT plugin search for Lab08 Lens found no exact match. Existing connected HubSpot provides a CRM alternative, but not equivalent technical diligence capabilities.
- Donor decision: map Lens' evidence -> observation -> assessment -> deal-stage workflow to Founder Engine's existing venture, investor, session, Q&A and immutable audit models. Evaluate API/terms and tenant boundaries before any implementation or sensitive data transfer. Avoid introducing a second canonical investor database.
- Acceptance: authorized per-tenant read, evidence-linked assessment, scoped stage transition, provenance receipt and independent permission check. STATUS: CAPTURED / NOT CONNECTED / NOT TESTED.


## 2026-11-15 — LiveVibe Lab AI-Native Venture Studio: delivery and investor action queue

Naming: LiveVibe Lab AI-Native Venture Studio is the first build and has a distinct investor-facing identity. PlatFormula.One is separate. Investor experience presents the studio's deal flow; internal build systems remain separate.

| Bucket | Candidate | Disposition and next test |
|---|---|---|
| Interactive HTML distribution | Send https://www.send.co/mcp/docs | User screenshot shows connected in Claude. Not connected in this ChatGPT session. Test self-contained pitch publication and mobile interaction; verify external API/CORS and permissions before connecting live Q&A. Plan-dependent custom domain, access controls and webhooks: https://www.send.co/pricing. No publication verified. |
| Investor discovery | OpenVC https://www.openvc.app/ | Founder investor search and tracked deck outreach advertised. No matching ChatGPT plugin found 2026-11-15; account, API, embedding, investor verification and terms unverified. Inspect signed-in founder workflow and whether external interactive pitch URLs can be shared; do not submit a pitch or contact investors without explicit authorization. |
| Real-time voice / avatar | LiveKit Agents https://docs.livekit.io/intro/basics/agents/ | Existing known candidate, not a new discovery. Framework handles realtime media and agent sessions; requires a running agent and LiveKit server/cloud. Provider plugins generally require separate authentication/billing https://docs.livekit.io/agents/models/realtime/. Test founder-engine evidence Q&A with interruption and actual provider, cost and latency; no working integration claimed. |
| Investor diligence documents | Papermark https://github.com/papermark/papermark | Separate document room candidate. Data rooms, Q&A and advanced permissions are in commercial enterprise code https://github.com/papermark/papermark/blob/main/ee/README.md. Review terms before reuse. No install or integration. |
| App building / execution | sandboxd https://github.com/tastyeffectco/sandboxd | MIT-licensed candidate: coding agents, container isolation and preview URLs, requires Docker. Compare with existing founder-engine; test on suitable host, do not assume Docker works on phones. Not installed/tested. |

P0: inspect and run existing founder-engine pitch flow before adding a new stack; prove question -> evidence-cited answer, access boundary and session receipt. P1: validate Send publication + backend connection and OpenVC founder workflow. Track actual tests and blockers here; vendor claims are not verified results.

**OpenVC update (2026-11-15):** Official beta page https://www.openvc.app/ai-startup-fundraising advertises MCP for ChatGPT, Claude and Codex, investor search, deck review, CRM and approval-based outreach. The page displays a beta request form requiring email and AI-app selection; no MCP endpoint was exposed on that page. No beta request submitted, account or connection verified. ChatGPT plugin directory search returned no OpenVC listing. Check actual beta access and permissions before relying on integration.

**Docfarm — interactive delivery candidate (2026-11-15):** User screenshot shows connected in Claude; no Docfarm tool in this ChatGPT session or directory search. Official MCP endpoint https://mcp.doc.farm/; support https://www.doc.farm/support. Vendor and Claude listing describe HTML hosting, live edits, share links, view tracking and access settings: https://claude.com/marketplace/connectors/docfarm. Compare with Send using same existing founder-engine pitch: responsive controls, scripts, live backend CORS and iframe restrictions, voice permissions, identity/access, view analytics, export, pricing/retention and link persistence. Free tier advertises HTML hosting for 30 days https://www.doc.farm/pricing. Vendor says HTML runs on isolated origin or sandboxed iframe https://doc.farm/security; actual founder-engine API connectivity not tested. No publication or integration verified. Separate investor-doc delivery from venture execution and accreditation verification.


## 2026-11-15 — Outright sale of packaged ventures and IP
User direction: sell individually defined, one-of-a-kind venture assets outright, potentially including concept, code, brand, research, functioning product where demonstrated, and IP diligence; buyer receives agreed exclusive rights. Do not confuse with accelerator admission, fundraising, licensing or sale of the entire PlatFormula portfolio. No listing or sale authorized by research request.

- Origination Studio https://origination.studio/ — advertises pre-revenue concept packages, brand, interactive site, business blueprint, research and 100% IP transfer with no retained equity. Vendor claims; no completed sale independently verified. Listing https://dealstream.com/d/biz-sale/info-commun/fikw0x describes portfolio review, diligence and full transfer.
- Acquire.com https://help.acquire.com/what-pre-revenue-businesses-are-allowed — pre-revenue acceptance limited to functional, differentiated, publicly accessible and transferable SaaS/AI; idea-stage and pre-revenue marketplaces excluded. Example https://app.acquire.com/public/mut0wyrx2a-own-a-developed-saas-platform-brand-founder-guided-launch-system-for-15k is a $15,000 asking price, not confirmed sale, for code, brand, website, launch materials and transition.
- StartExus https://www.startexus.com/browse/pre-revenue — lists pre-revenue projects/MVPs with code and brand; individual claims and asking prices unverified. Due diligence and fees TBD.
- Idea Exchange https://www.ideaexchange.io/ advertises outright IP, bidding and other terms; listing and completed transactions unverified; due diligence required.
- Deal terms: precisely define exclusive assigned assets, shared platform components and third-party licenses, excluded ideas and any promised restrictions, transfer and acceptance milestones; counsel to review enforceability and patent disclosure. Never claim unfiled idea is patent pending or guaranteed patentable. USPTO https://www.uspto.gov/learning-and-resources/support-centers/inventors-assistance-center-iac ; public disclosure and offers can affect rights https://www.uspto.gov/patents/basics/international-protection/filing-patents-abroad.
- First action: inventory actual repos, designs and evidence; pick one candidate, grade actual state and ownership, produce private buyer packet with verified evidence and unknowns. No invented valuations or customer claims.


## 2026-11-15 — OpenSlice / presentation / investor network / phone correction

- OpenSlice is founder's name for selecting and stitching existing components; confirm name availability separately, do not assume ownership. Candidates: https://github.com/totalumlabs/ai-app-builder-open (MIT interface; requires Totalum API for code generation and hosted runtime, costs/rights must be checked); https://github.com/stackblitz-labs/bolt.diy (MIT source; multi-provider builder, check WebContainers commercial terms); https://github.com/tastyeffectco/sandboxd (MIT, Docker self-hosted agent sandbox). They are builder wrappers, not verified automatic component-curation/licence-vetting solutions. Pair curation with https://docs.deps.dev/api/v3/ (package/dependency metadata and advisories) and existing provenance methods; verify licences and actual integration.
- Jotform Presentation Agent https://www.jotform.com/help/what-is-jotforms-presentation-agent/ advertises generate or import slides, live voice Q&A, narration, avatar, forms and shareable links. D-ID Presentation Mode https://www.d-id.com/interactive-presentations/ advertises upload and live avatar Q&A. Provider claims only; no test, verified costs or NVIDIA Omniverse backend attribution. NVIDIA ACE https://docs.nvidia.com/ace/overview/latest/index.html is avatar infrastructure, not verified packaged pitch builder.
- Investor distribution: OpenVC founder discovery https://www.openvc.app/ai-startup-fundraising; Cherub founder/angel network https://www.investwithcherub.com/; Wefunder private rounds https://wefunder.com/private-round. Each has distinct eligibility, approval and terms; no automatic access, accreditation verification, embedding or fundraising approval established.
- OpenCyclone https://github.com/Exorust/opencyclone is independent of Cyclon and built on OpenCyvis; developer install guide https://opencyclone.vercel.app/install.html requires computer/USB+ADB initially and on-device wireless debugging on reconnect. Project states Pixel 7 tested, early software. Do not describe as zero-ADB.
- OpenCyvis upstream https://github.com/opencyvis/opencyvis-phone README documents standard APK, Shizuku as alternative if already running, or on-device wireless ADB; no custom OS in standard mode. Shizuku itself may depend on debugging/root to start. Virtual display, takeover, provider and phone compatibility claims unverified on S25/S26. No assumption ChatGPT session can directly invoke its local actions.
- Desktop Commander list_devices call timed out 2026-11-16 UTC; no device ID, no S25/S26 probe or installation occurred. Re-identify target before writes; do not direct credentials to chat.
- Acceptance: one real selected component curation with source/license; one live narrated pitch with user Q&A; valid investor discovery/consent pathway; independently verify on desired phone one visible screen and reversible tap with intervention. No automatic mixing of investor data or external communications.


## 2026-11-15 — OpenSlice mixer and avatar pitch candidates
Founder direction: OpenSlice is a composition layer that selects and combines existing working capabilities, based on the desired result, without presenting a mock selector as a finished engine. LiveVibe Lab remains separate investor-facing studio. One real end-to-end demonstration first.

- Atoms.dev: official https://atoms.dev/ and https://help.atoms.dev/ advertise app building, visual editing, GitHub sync/export and Atoms Cloud auth/database/hosting. No public builder-control MCP endpoint verified; do not confuse https://docs.atoms.tech/mcp (a different requirements-management provider). Private ChatGPT skills-only plugin https://chatgpt.com/plugins/plugins_6afa80eef1208191bb45225bd9ffa50c was created; this provides a workflow, not an Atoms.dev connection. White-label builder/resale terms unverified. GitHub sync is a possible project handoff, not direct control of Atoms.
- Tavus https://www.tavus.io/ advertises real-time digital people that present slides, join video meetings and demonstrate products by screen sharing; https://www.tavus.io/cvi describes API. Test actual availability, price, commercial/white-label rights, citations and mobile latency.
- D-ID https://www.d-id.com/interactive-presentations/ advertises interactive slide presentation and live questions; https://www.d-id.com/features/ advertises MCP for API/docs/account. Actual connector and account not connected or independently tested.
- Jotform https://www.jotform.com/help/what-is-jotforms-presentation-agent/ advertises generate/import, voice narration, viewer Q&A, forms and analytics. Test quality, embedding, pricing, founder voice rights.
- HeyGen LiveAvatar https://help.heygen.com/en/articles/12758516-introducing-liveavatar advertises real-time avatar API; deck navigation needs a separate integration unless proven otherwise.
- Docfarm https://www.doc.farm/support and Send https://www.send.co/mcp/docs are delivery/HTML-hosting candidates already shown connected in Claude, not avatar engines or investor networks.
- Ambiguous https://www.ambiguous.ai/agents/mcp is a possible authenticated shared resource layer for documents, slides, CRM, tasks and forms; its connector access and which modules are enabled need actual workspace verification.
- Acceptance: one sourced venture -> composed approved slide presentation -> real avatar narrates -> viewer interrupts with a question -> supported answer grounded in evidence -> inquiry captured with consent -> session and costs recorded. Verify before sharing and report failures.
