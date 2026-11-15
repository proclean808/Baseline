# PlatFormula.One — Venture Foundry Competitive Intelligence Registry
Updated: 2026-11-14
Status: RESEARCH INDEX; not an implemented venture foundry.
Owner: PlatFormula.One
Principle: source-backed claims; distinguish marketed capability from verified execution.

## 01 AI-native venture studios
| Company | URL | Relevance | Validation |
|---|---|---|---|
| AI Ventures | https://ai.ventures/ | Autonomous portfolio creation, agent pods, investor gating | Verify claims independently |
| Seshadri Ventures | https://www.seshadri.vc/ | Shared agentic workforce, legal and venture services | Verify claims independently |
| Meta3Ventures | https://meta3ventures.com/about/ | Agent governance, evidence, authority gates | Verify claims independently |
| Inevitable AI Group | Search official company materials | AI-native SaaS venture formation | Verify company and funding |
| The Unnamed Roads | https://www.theunnamedroads.com/investors | Founder-led multi-venture AI operations | Verify claims independently |
| Athanor | https://athanor.studio/ | Venture dossiers, operational telemetry | Verify claims independently |
| Pencil Ventures | Search official company materials | Vertical AI venture studio | Verify |
| Misfit Labs | Search official company materials | AI-native venture development | Verify |
| DOT_DOT AI-Native Ventures | Search official company materials | AI venture building | Verify |
| Founders Factory | https://foundersfactory.com/ | Venture studio benchmark | Verify specific program |

## 02 Idea inventory
- VentureVault: https://www.venturevault.space/ — publicly advertises 1,000+ curated startup ideas, research and scoring; these are marketing claims, not evidence of 1,000 launched companies.
- Candidate source repository (license, ownership and code quality not yet audited): https://github.com/Stevekaplanai/venturevault

## 03 Investment and crypto network
- Venture Vault VC: https://venturevault.vc/ — separate entity from venturevault.space; investor screening, tokenomics, fundraising context. Verify current terms.

## 04 Recurring hackathon infrastructure
- Brightidea: https://www.brightidea.com/solution/hackathon/
- Exact advertised metric: "We launch a new Hackathon event every 47 hours."
- Interpretation: platform-wide launch frequency, NOT hackathon duration; self-reported marketing metric.
- Extract: event scheduling, judging, project rooms, submission scoring, operational analytics.

## 05 Adjacent competitions and factory benchmarks
- Noetic: https://www.mynoetic.com/ — enterprise build sprints (verify exact cadence).
- Iterate + Boardy: autonomous research hackathon (verify event).
- EVOLVE: https://evolve-8090.devpost.com/rules — software-factory challenge (verify).
- Agentware: https://www.agentwarehack.com/ — unattended-agent competition (verify).

## 06 Live investor interface technology
- reveal.js: https://github.com/hakimel/reveal.js — presentation renderer.
- Naimi presentation-kit: https://github.com/NaimiAI/presentation-kit — evaluate source/license.
- Requirement: no static full deck exposed; presentation assembled on demand from approved, versioned evidence.
- Public teaser -> live investor Q&A -> identity/qualification -> NDA/authorization -> approved diligence.
- Reject/terminate abusive sessions with documented rules, review and appeal; no unsupported identity inference.
- No payment or investment collection without compliance, investor eligibility and proper legal workflows.

## 07 Proprietary execution architecture
- ConductorCLAW: scheduling and routing.
- Central Sentry: authorization policy decision point.
- Grounding Fabric: evidence and provenance.
- Venture Cells: per-company tenant, data, budget, identity, lifecycle and agent roster.
- S25/S26: prior direct SSH/compute probes; not proof of production autonomy.
- 400 concepts is an intake capacity target, not a count of operating companies.

## 08 Implementation backlog and acceptance gates
1. Ingest concept records with unique ID, provenance, market, customer, thesis and confidence.
2. De-duplicate and score without inventing market metrics.
3. Provision three isolated venture-cell records with separate permissions and budgets.
4. Render a public venture card from versioned data.
5. Start live Q&A grounded in approved dossier; abstain when evidence missing.
6. Enforce access decisions server-side and log audit events.
7. Generate investor session summary and evidence-linked presentation; no public export of confidential materials.
8. Test denial, cross-tenant leakage, revocation, and unsupported-claim handling.
9. Expand from 3 to 400 records only after verified ingestion and isolation tests.

## Evidence discipline
- SOURCE CLAIM: vendor says something.
- VERIFIED: independently tested or documented with reproducible evidence.
- PROPOSED: design only.
- IMPLEMENTED: committed code with reproducible test.
- DEPLOYED: production URL and deployment receipt.
Do not promote one state to another without evidence.

## 2026-11-14 discovery — LinkedIn Mobile / cross-device agents
- LinkedIn engineering, primary source: https://news.linkedin.com/2025/linkedin-s-ai-stack--expanding-to-build-tomorrow-s-agents — agent skill registry, orchestrator, synchronous/asynchronous messages, mobile/web clients, cross-device state sync, OpenTelemetry tracing, access control. Published architecture, not proof of code reuse by others.
- LinkedIn Cognitive Memory Agent, primary source: https://www.linkedin.com/blog/engineering/ai/the-linkedin-generative-ai-application-tech-stack-personalization-with-cognitive-memory-agent — persistent stateful context and runtime learning; published March 26, 2026.
- MWM AI Mobile Squad, primary announcement: https://www.googlecloudpresscorner.com/2026-06-04-MWM-AI-Partners-with-Google-Cloud-to-Launch-New-Mobile-Agents-for-App-Creators-and-Entrepreneurs — designer/product/developer agents building native Android/iOS apps; under-three-minute claim is vendor-stated, not independently benchmarked.
- AI Ventures, official: https://ai.ventures/ — now advertises 30 startups and gated investor sign-in; reconcile changing portfolio counts against archived snapshots before reporting growth.
- Plugin gap: available LinkedIn connector supports person lookup, not generalized LinkedIn post/feed search or Android app control. Social intelligence options discovered: Clay, Similarweb, ZoomInfo (not connected; capabilities and terms require validation).
- Follow-up: compare published architecture to ConductorCLAW and S25/S26; prioritize cross-device state sync, scoped agent registry, auditable grants, and event-driven watcher. Do not infer IP theft or unauthorized access from functional similarity.

## 2026-11-14 deep slice — MWM AI Mobile Squad / Mod Squad comparator
Primary evidence: https://www.googlecloudpresscorner.com/2026-06-04-MWM-AI-Partners-with-Google-Cloud-to-Launch-New-Mobile-Agents-for-App-Creators-and-Entrepreneurs ; https://mwm.ai/mwm-ai ; https://mwm.ai/pricing ; https://mwm.ai/ ; https://www.linkedin.com/company/mwmcompany
- Agents: Theo (product discovery/brief), Mira (design system/screens/icons), Cody (SwiftUI/Kotlin native build); other named agents shown as coming soon. Sequential handoffs share context. Distinguish claimed average <3 minutes to first design from claimed prompt-to-app in <3 minutes; neither independently benchmarked.
- Infrastructure: Gemini Enterprise Agent Platform, Gemini models and Nano Banana; Cloud Run, Cloud Spanner, Cloud Storage; WebSocket orchestrator and mobile build farm across three regions, per June 4 vendor/Google announcement. Public source does not expose internal implementation or an open-source repo.
- Lifecycle: AI builder -> MWM Console (revenue, ASO, analytics) -> MWM Publishing (growth/user acquisition partnership) -> MWM Intelligence (proprietary app performance data). Company claims 1B+ downloads and 14 years expertise; unverified.
- Published pricing at research time: Pro $49/mo 300 credits, 3 publications; Pro+ $149/mo 1000 credits, unlimited publications, source export; enterprise custom. Runtime usage separate; publishing separate revenue-share. Recheck before procurement.
- Risks/constraints: vendor lock-in, source export tier, native signing/publishing authority, app-store policy review, recurring runtime cost, generated-code provenance, and portfolio tenant isolation. No independent evidence for 400 simultaneous companies.
- Mod Squad proposed slices: (1) concept intake/score; (2) PM/design/code agent chain; (3) build farm and test on S25/S26; (4) signed artifacts and evidence; (5) publish with approvals; (6) operate telemetry and customer support; (7) portfolio learning; (8) isolated venture cells. Claims are PROPOSED until code and tests exist.
- Comparative conclusion: MWM already claims BUILD/RUN/SCALE; avoid falsely saying it only builds apps. PlatFormula differentiator would need independently demonstrated cross-device execution, multi-venture isolation, verified autonomous operations, and live investor access.

## 09 Mobile AI application factories — MWM Mobile Squad
**Canonical bucket:** 09 MOBILE-APP-FACTORIES (cross-reference 07 proprietary execution architecture and 08 implementation backlog).
- **Company/product:** MWM AI / Mobile Squad — https://mwm.ai/mwm-ai
- **Source:** https://www.googlecloudpresscorner.com/2026-06-04-MWM-AI-Partners-with-Google-Cloud-to-Launch-New-Mobile-Agents-for-App-Creators-and-Entrepreneurs
- **Sub-buckets:** 09.1 Product discovery (Theo); 09.2 UX/design (Mira); 09.3 Native engineering (Cody); 09.4 Orchestration/shared context; 09.5 Cloud build infrastructure; 09.6 Monetization; 09.7 Operational analytics; 09.8 Distribution/growth.
- **Commercial:** https://mwm.ai/pricing — previously observed Pro $49/month and Pro+ $149/month; reconfirm before purchase.
- **Mod Squad reuse targets:** isolated venture-cell intake; agent handoff contracts; device test farm; signed test evidence; human-approved store publishing; post-launch operations; portfolio learning.
- **Verification status:** vendor claims SOURCE-CLAIMED; Mod Squad extensions PROPOSED, not IMPLEMENTED or DEPLOYED.
- **Acceptance gates:** independently reproduce native app build; inspect source export/license; verify on S25/S26; capture build/test receipts; validate tenant isolation; calculate per-app marginal cost.
