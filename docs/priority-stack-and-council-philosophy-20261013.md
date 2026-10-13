# PlatFormula.One — priority stack and council brief

Recorded October13,2026. Scope: owner-approved technical briefing; private owner notes omitted. This is a board/simulation/evaluation workbench in development.

## Operating philosophy

Fork existing components after source and license review; build justified gaps; test on the target runtime; ship evidenced outcomes. Shared durable state and isolated per-seat workspaces coordinate replaceable model seats. Nomination, access, delivery, acknowledgment, execution and verification are distinct. The first two exchanges remain owner-reviewed.

NAVAM provides relevant source-available reference products. Its published workflow is Fork/Vibe/Ship; our working adaptation is fork/build/verify/ship. Vendor performance/test-coverage claims were not independently reproduced. Check each component license before reuse. https://www.navam.io/

## Priority elements

| Layer | Element and source | Intended function | Current evidence/status |
|---|---|---|---|
| Coordination | [Baseline](https://github.com/proclean808/Baseline) | Shared source, evidence and approved handoffs | Private feature branches; not automatic model admission |
| Coordination | [continuity.py](https://github.com/proclean808/Baseline/blob/feat/device-control-adapter/harness/continuity.py) | Single-executor command admission/checkpoints | 17 S26 fixture tests passed; executor enrollment not completed |
| Coordination | [pair-chain](https://github.com/proclean808/Baseline/tree/codex/pair-chain-hardening-20261013/packages/pair-chain) | Typed repository handoffs | Branch reconciliation needed: recursive hashing versus newer signing patch |
| Coordination | [Co-ordinator / Steel Bear Trap](https://github.com/proclean808/Baseline) | Owner console and scoped capability policy | Product labels; console/routing implementation in progress |
| Models | [Claude Code](https://code.claude.com/docs/en/overview) | Existing subscription CLI seat | S26 bounded plain-answer request verified; not admitted as unrestricted executor |
| Models | [ChatGPT / Codex](https://github.com/openai/codex) | Owner coordination and coding seat | Work session active; phone Codex login absent at last check |
| Models | [Gemini](https://gemini.google.com/) | Research applicant | Access and target-runtime handshake unqualified |
| Models | [Mistral](https://mistral.ai/) | Alternative model applicant | Access and target-runtime handshake unqualified |
| Models | [DeepSeek](https://www.deepseek.com/) | Alternative model applicant | Access and target-runtime handshake unqualified |
| Models | [Grok](https://grok.com/) | Additional optional provider | Not included in initial five-seat nomination; adapter unqualified |
| Models | [llama.cpp / Ollama](https://github.com/ggml-org/llama.cpp) | Local inference lane | Model availability and latency need target tests |
| Protocols | [MCP](https://modelcontextprotocol.io/) | Tool/resource interface | Authenticated local S26 MCP works; external connector wrappers still fail |
| Protocols | [A2A](https://a2a-protocol.org/) | Agent task interoperability | Candidate protocol integration |
| Protocols | [CloudEvents](https://cloudevents.io/) | Portable event envelopes | Candidate schema mapping |
| Protocols | [gRPC](https://grpc.io/) | Typed service transport | Candidate transport; no live council bus claimed |
| Routing | [LiteLLM](https://docs.litellm.ai/docs/proxy/quick_start) | Multi-provider model gateway | Candidate; requires provider entitlement/credentials, not subscription conversion |
| Orchestration | [Hatchet](https://hatchet.run/) | Durable workflows and worker scheduling | Confirmed requested H-name; not installed |
| Orchestration | [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Stateful graph orchestration alternative | Candidate; choose against Hatchet by workload |
| Orchestration | [OpenManus / MetaGPT](https://github.com/FoundationAgents/OpenManus) | Planning and role coordination donors | Source candidates; no native Termux runtime qualification |
| Context | [sessions](https://github.com/nicknisi/sessions) | Coding-session recall/hydration | S26 1.31.0 installed;70 fixture tests and scoped hook verified |
| Context | [ThreadLocker / ThreadMerge / MindMeld](https://github.com/proclean808/Baseline) | Export intake, normalization and shared context concepts | Thread inbox running; zero real account exports imported |
| Context | [KAGE / ai-chat-exporter](https://github.com/revivalstack/ai-chat-exporter) | Visible transcript viewing/export donors | KAGE prior tests reported; browser export installation unqualified |
| Context | [Open WebUI / LibreChat / TypingMind](https://docs.openwebui.com/features/chat-conversations/data-controls/import-export/) | Conversation import/export clients | Alternatives researched; not phone-installed |
| Context | [Obsidian / Hermes](https://hermes-agent.nousresearch.com/) | Human-readable vault and agent-runtime donor | Recovered candidates; present runtime not verified |
| Phones | [Termux / Termux:API](https://github.com/termux/termux-api) | Android CLI and permission-bound device functions | Termux works; API speech and battery probes timed out |
| Phones | [Remote Desktop Commander](https://github.com/wonderwhy-er/DesktopCommanderMCP) | Authorized phone terminal/file access | S26 live; direct S25 endpoint offline |
| Phones | [Syncthing](https://syncthing.net/) | Cross-phone file exchange | Beta ping ACK verified; shell/model-consumption not proven |
| Phones | [Join / Automate](https://joaoapps.com/join/) | Push/events and Android workflows | Join12 fixtures; live authentication absent. Automate current flows unqualified |
| Phones | [Shizuku / ClosePaw / PokeClaw](https://github.com/agents-io/PokeClaw) | Android control donors | Recovered ClosePaw/Shizuku reports; PokeClaw APK verified but not installed |
| Voice | [agentctl / Dicio / Vosk / openWakeWord](https://github.com/DicioTeam/dicio-android) | Explicit voice control and wake-word donors | agentctl20 fixture tests/model text verified; live audio failed; Dicio installation unconfirmed |
| Browsers | [Steel](https://steel.dev/) | Browser infrastructure and observable browser sessions | Source candidate; no new install or paid session |
| Browsers | [Browser Use](https://browser-use.com/) | Browser agent framework/service | Connector callable; no metered run made |
| Browsers | [Opera / Ego / Tandem](https://www.opera.com/) | Browser interfaces and shared-session donors | Opera unavailable; Ego CLI absent here; Tandem runtime unqualified |
| Research | [Firecrawl](https://www.firecrawl.dev/) | Authorized web collection and structured source intake | Available connector; no billed collection in this continuation |
| Research | [YC Directory / Product Hunt](https://www.ycombinator.com/companies) | Public startup/product source registry | Three source records saved; bulk collector not built; PH API needs token/permission |
| Automation | [Make](https://www.make.com/) | Connected SaaS scenario orchestration | Existing scenarios inspected; source harvester has no storage path; OneDrive authorization pending |
| CRM | [HubSpot](https://www.hubspot.com/) | Customer/company/deal/ticket lifecycle | Core reads available; writes require reauthorization |
| Artifacts | [SharePoint / OneDrive](https://www.microsoft.com/microsoft-365/sharepoint/collaboration) | Private per-seat artifacts | Personal OneDrive owner-only items observed; team SharePoint and per-seat silos not provisioned |
| Artifacts | [Google Drive](https://workspace.google.com/products/drive/) | Private artifact silo alternative | Connector capability present; silo write/access verification pending |
| Observability | [Execution ledger / Watchdog](https://github.com/awesamarth/watchdog) | Evidence records and visible agent activity | Baseline ledger fixture-tested; Watchdog Codex/Pi candidate, not installed |
| Observability | [Langfuse / LangSmith / OpenTelemetry](https://langfuse.com/) | Tracing and evaluation instrumentation | Candidates; separate operational traces from authoritative receipts |
| Validation | [Purple Team / NightVision / PCAPdroid](https://github.com/emanuele-f/PCAPdroid) | Owned-system test, observe, validate and repair | Purple Team functional role; NightVision scan not run; PCAPdroid runtime unqualified |
| Product | [Private operator / Vercel](https://vercel.com/) | Owner cockpit and deployment | S26 private app installed;64 project protections verified; public Manus domain remains separate |
| Presentation | [LiveKit / Pitch / OpenDeck / OpenAvatarChat](https://livekit.io/) | Meetings, decks and avatar interfaces | Private six-slide panel installed; LiveKit unconfigured; other integrations candidates |
| Development | [Gitstack](https://github.com/stevearc/gitstack) | Stacked branches and review workflow | Prior target tests reported; fresh qualification separate |
| NAVAM | [Lattice](https://www.navam.io/) | Infrastructure research and cited vendor evaluation donor | Vendor-described candidate; not our Logic Lattice |
| NAVAM | [Sentinel](https://www.navam.io/products/sentinel.html) | Visual agent-testing donor | Vendor-described candidate; source/license/runtime review needed |
| NAVAM | [Command](https://www.navam.io/products/command) | Terminal multi-provider workflow donor | Vendor-described candidate; no phone install or provider entitlement assumed |
| NAVAM | [Memo](https://www.navam.io/products/memo.html) | Browser content capture donor | Vendor-described candidate; compatible-browser qualification pending |
| NAVAM | [Trends / Moments](https://www.navam.io/products/trends) | Technology intelligence and graph-dashboard donors | Vendor-described candidates; no independent outcome validation |
| NAVAM | [OpenVolo / Navam Invest](https://www.navam.io/) | CRM and specialized-analysis reference donors | Candidate components; no purchase, deployment or investment recommendation |

## Purple Team and product accountability

Purple Team coordinates scoped testing, defensive observation, validation and repair for systems we own or are authorized to assess. The proposed Bot Roast/Bad Bots/Dirt-Clawed labels cover evidence-based product review and failure analysis. Publish reproducible findings and correction status; do not label predictions about financing, audience size, widespread bans or motives as verified outcomes. No public campaign or outreach is authorized by this brief.

## Research intake

Public YC/product listings are valid source-intake targets. Seed records are in council/registry/public-source-seed-20261013.json. This is not a claim of full YC or Product Hunt coverage. Each retained fact has a URL, retrieval timestamp and verification state. Product Hunt API documentation requires an access token and permission for business use: https://api.producthunt.com/v2/docs . Do not replace missing permission with a sign-in bypass. Authorized public research can continue using suitable permitted sources.

## Immediate blockers

Voice remains job one: the model text path works; Termux:API live speech and battery response failed. The new shared console is being implemented, with owner-only routing pending test. Real account-wide exports, live second-phone command/context access, API/connector authentication, cloud silos and deployed executor admission remain separately gated. The earlier90-name catalog and1,239 advertised tool metadata entries are broader references, not1,239 installed integrations.
