# Council software catalog and recovered project intelligence

Recorded 2026-10-13, PDT. Baseline source commit: `b61ff72a430ebb24dd76e8a5bcba62ed498eb148`.

This catalog separates usable software, runtime evidence, research candidates, owner terminology, and unresolved names. It is an engineering intake for PlatFormula.One, not a claim that all components already form one functioning customer product.

## Recovery scope and accounting

The requested recovery window is September 29–October 13, 2026. This worker attempted Personal Context retrieval for that exact window; it returned unavailable. Root reported an earlier successful retrieval naming sessions, ai-chat-exporter, automate core8, ClosePaw, PhoneCLAW, OpenClawAndroid, GStack, and model Council seats. This is attributed recovery evidence, not the full conversation corpus.

Two existing documents were read completely: RSI_Industry_Edge_Muse.md (264 lines) and MySTROW_Capability_Audit_and_Service_Summary_2026-10-12.md (81 lines). Root had already read Auto_Mono_Threading_Muse.md and the Atoms plan; they were not redundantly fetched. The visible conversation and retained source-group were used for additional exact names. Source existence does not establish installation, licensing clearance, interoperability, or customer readiness.

Twenty-four core entries are retained below, including the newly qualified existing OpenCode runtime, agentctl voice adapter, observed Make scenarios and pinned PokeClaw download. Public upstream pages were opened for the external entries, with focused README/documentation checks. KAGE's public web open failed; its upstream README was retrieved through GitHub. Termux's landing page redirected; the official app repository supplied the applicable documentation. No claim is made to have read every file, every paper appendix, all 110 prior drawer entries, or fifty completed donor teardowns.

Current runtime tool metadata contains **1,239 advertised tool names**, preserved in `knowledge/operator/tool-inventory-20261013.json`. The inventory includes runtime helpers and app endpoints. Every metadata-only entry is reported, not authenticated or installed. Only first description paragraphs are retained; detailed schemas, account metadata, and embedded URLs were excluded.

## Core software and current state

Verified means the precisely stated evidence passed in the stated environment. It does not mean production-ready, independently signed, or available to every Council seat. Reported means prior receipt or owner/root report requires the noted fresh check. Blocked names the current concrete prerequisite. Unverified means recovered or researched without target-runtime proof.

| Software | Current role | Runtime/platform | State | Evidence |
| --- | --- | --- | --- | --- |
| [sessions](https://github.com/nicknisi/sessions) | Search, archive and hydrate local coding-session history | S26 Termux / native Bun | verified / installed_verified | Root tool observations 2026-10-13: S26 native Bun 1.4.3, sessions v1.31.0 pinned 663f2dfdb13df55b8581c9402d9b6793e829f8da; FTS5 and 70 fixture tests passed; native wrapper TMPDIR fixed; Claude context hook configured at 19:07:15Z |
| [ThreadLocker / thread inbox](https://github.com/proclean808/Baseline/blob/codex/phone-control-plane-recovery-20261013/scripts/thread_inbox.py) | Normalize authorized exports and dispatch scoped context packets | Python 3 / local filesystem | verified / phone_fixture_tests_watch_running | Root and thread-worker observations: 9 author tests after tamper fix, phone fixture checks; supervised Termux watcher running; 0 real account imports and 27 unsupported ZIPs |
| [Execution evidence ledger](https://github.com/proclean808/Baseline/blob/codex/phone-control-plane-recovery-20261013/scripts/execution_ledger.py) | Record actor/task phases and evidence hashes | Python 3 POSIX / fcntl | verified / host_and_phone_fixture_tests | 10 author tests; root reports 10 phone fixture tests and independent website-worker review; committed-source installation pending root integration |
| [Remote Desktop Commander](https://github.com/wonderwhy-er/DesktopCommanderMCP) | Authorized terminal/filesystem access to connected phone | MCP / connected Termux process | verified / live_endpoint_verified | This worker ran bounded Baseline entry on S26 device 75748641-cd2a-471f-b46b-1222b147e227 at 18:53Z |
| [Join](https://joaoapps.com/join/) | Cross-device push and Tasker integration | Android + web/API | blocked / adapter_tests_live_blocked | Root current observations: Join adapter 12 phone fixture tests; independent website-worker review; live API key absent |
| [Automate](https://llamalab.com/automate/) | Permission-bound device flows and event triggers | Android app / LlamaLab flowcharts | unverified / researched | Vendor docs inspected; root PersonalContext recovered automate core8 |
| [Dicio](https://github.com/DicioTeam/dicio-android) | On-device voice assistant and app launch front end | Android app; Vosk STT + openWakeWord | reported / download_verified_install_unverified | User Termux transcript: APK fetched, checksum check passed, termux-open invoked |
| [PCAPdroid](https://github.com/emanuele-f/PCAPdroid) | Observe traffic generated by owned phone apps | Android / local VPN capture | unverified / researched | Original user F-Droid link and upstream repository inspected |
| [DroidDeck](https://github.com/Droid-Deck/DroidDeck) | Optional Linux desktop/app runtime on supported Android GPU | Android 9+ / supported Adreno / proot | unverified / researched | Upstream README and local donor README inspected |
| [Claude Code](https://code.claude.com/docs/en/overview) | Authenticated bounded coding execution seat | CLI / S26 existing installation | verified / auth_verified_by_root | Root auth observation: Claude PRO=true; earlier real private operator Claude request reported HTTP200 in7.69 seconds; no new generation by this worker |
| [Codex CLI](https://github.com/openai/codex) | Coding seat with JSONL execution events | CLI / existing phone installation path to recheck | blocked / signed_out_by_root | Root tool auth observation on S26 2026-10-13 18:56Z: Codex not logged in |
| [Gitstack](https://github.com/stevearc/gitstack) | Manage stacked Git branches and pull requests | Python + Git; GitHub CLI for PR operations | reported / prior_install_tests_fresh_check_pending | Earlier retained target verification: split/navigation/push/pull/restack/dirty-work refusal passed |
| [KAGE](https://github.com/farmcan/kage) | Find, replay, fork and bridge visible coding transcripts | Node.js >=20 / local CLI and viewer | reported / prior_install_tests_fresh_check_pending | Earlier retained target verification: 172 tests; local read-only viewer |
| [Termux](https://github.com/termux/termux-app) | Android-native terminal/package execution environment | Android / bionic; packages built for Termux | verified / live_runtime_verified | This worker's remote entry completed in /data/data/com.termux/files/usr/bin/bash |
| [ai-chat-exporter](https://github.com/revivalstack/ai-chat-exporter) | Export visible conversations from supported web interfaces | Tampermonkey / compatible browser | unverified / researched | Root PersonalContext recovery and current upstream README |
| [Hatchet](https://docs.hatchet.run/v1) | Durable workflow/worker orchestration candidate | Service + PostgreSQL / Python, TypeScript, Go or Ruby workers | unverified / researched | RSI report designated existing orchestration candidate; current vendor docs read |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) | Stateful graph orchestration alternative | Python / configured persistence backend | unverified / researched | RSI report + official overview |
| [GEPA](https://gepa-ai.github.io/gepa/) | Evaluate and optimize prompts/procedures against datasets | Python / evaluator + model adapter | unverified / researched | RSI report + official examples inspected |
| [OpenAvatarChat](https://github.com/HumanAIGC-Engineering/OpenAvatarChat) | Avatar voice UI candidate with separate compatible backend | Desktop/backend Python and avatar/ASR dependencies; Android browser client concept | blocked / desktop_phone_mismatch | User install failed on aarch64-linux-android; user clarified desktop script; prior backend requirements review |
| [Atoms](https://atoms.dev/) | Website/app build and repair platform candidate | Hosted web platform / authorized project integration | unverified / researched | Root already read Atoms project plan; current vendor homepage inspected |
| [OpenCode](https://opencode.ai/) | Existing coding seat and synthetic session import/export | S26 Android launcher forwarding through existing glibc compatibility layer to GNU/Linux backend | verified / existing_runtime_doctor_and_synthetic_session_verified | Root 2026-10-13 19:49Z observations and docs/agentctl-termux.md: doctor PASS; isolated one-session import/export passed |
| [agentctl voice](https://github.com/proclean808/Baseline/blob/codex/phone-control-plane-recovery-20261013/scripts/agentctl.py) | Explicit speech-to-text → existing Claude account → text-to-speech turn | S26 Termux / Python / existing Termux API speech and TTS | verified / installed_16_host_phone_fixtures_live_audio_pending | Root 19:49Z reports installation, doctor PASS and 16 host/phone fixture tests; source documentation read locally |
| [Make / Source Harvester / BotCaterpillar](https://www.make.com/) | Inspect and repair existing automation scenario wiring | Connected Make account / hosted scenarios | verified / scenario_metadata_observed_pipeline_incomplete | Root 19:49Z observed Source Harvester 6336337 active single gateway webhook with no downstream storage/modules; BotCaterpillar 6179008 active on-demand with two OpenAI API steps; zero queried runs September29–October13 |
| [PokeClaw / PocketClaw](https://github.com/agents-io/PokeClaw) | Local-first Android phone-control donor candidate | Android arm64 APK; actual model/GPU/automation pending | reported / apk_download_sha_verified_not_installed | Root pinned APK download SHA256 6c3e3179b53ef8533ed3af1cfb3eb5a0801abd53b2d86aec5e45b6180b686e0d; docs/agentctl-termux.md source checks |

## Practical connection order

1. Keep S26 as the observed execution endpoint. The second phone's Desktop Commander endpoint remains offline. Root observed a connected Syncthing peer named Council Beta · S25 Ultra, sharing send/receive folder pf1-council-artifacts at ~/storage/shared/PlatFormula-Council. Remote shell control and worker consumption remain unverified; a harmless ping file roundtrip was acknowledged by beta at 2026-10-13T19:57:09.120Z. The receipt says ACK, action_performed=none and reason=harmless-ping-accepted. This verifies the file-based ping contract only, not shell/model context access or cryptographic hardware binding. Endpoint naming is not device identity; the S25U-labelled connection returns S26 model SM-S948U1.
2. Use installed sessions for local coding-session recall, and the private thread inbox for supplied account exports. The watcher is running but has ingested **zero actual account exports**; 27 unsupported ZIPs are not account history.
3. Emit execution evidence alongside work and retain the last head hash independently. The ledger verifies sequence and content integrity, not authorization, hidden reasoning, or model understanding.
4. Qualify one authenticated Council execution seat at a time. Claude authentication was observed; Codex was signed out. Gemini/Grok/Ollama availability and live refresh need individual target tests.
5. Use Join/Automate for permitted device events after owner credentials and actual device flows are ready. Twelve Join fixture tests do not establish an authenticated live relay.
6. Connect the website's customer assistant to an approved ordinary product backend and explicit stack templates. Validate chat → requirement capture → generated stack manifest → build/deploy → customer-visible result. Root verified the private operator cookie/reload/saved-stack flow. The customer-facing end-to-end flow is not declared shipped. Vercel checks completed: 64/64 authenticated checks passed; 49/49 anonymously checked endpoints blocked HTTP access.
7. Add Hatchet or a scoped LangGraph layer when crash/restart, deduplication and replay behavior are defined. GEPA can then optimize instructions against held-out outcomes. Neither parallel instances nor copied replies alone demonstrate recursive model-weight improvement.

## Concierge and avatar roles

These are proposed functional role emulations. They do not impersonate a real person or establish independent human identities. A portrait/voice interface can front a chosen model seat, while the ledger records its actual runtime identity.

| Role | Responsibility | Evidence required |
| --- | --- | --- |
| Concierge | Turn owner/customer intent into a bounded task and stack requirements | Intent record, scope, applicable template and missing fields |
| Librarian | Recover source threads and issue context packets | Source hashes, message counts, lineage and consumed context watermark |
| Operator | Execute approved bounded tools on connected devices or repositories | Tool invocation/result, return status, changed-file hashes |
| Verifier | Independently reproduce outcomes and inspect failures | Separate test evidence and unresolved claims |
| Customer assistant | Explain supported offerings and collect requirements | Ordinary approved backend, tenant boundaries and actual end-to-end product test |

Five roles can be backed by five task workers when permitted, but model/account usage limits and device resources remain real. Their names are interface labels. Raw provider reasoning is not exposed by OpenAI's documented API; supported summaries and observable tool events are the legitimate visibility surface. KAGE likewise documents visible transcript export rather than hidden reasoning or live tool state.

## Recovered names retained without installation claims

These are additional names recovered from the stated bounded sources. Their links are reference identities, not fresh deployment proofs. Null/unresolved URLs are preserved rather than inventing repository matches. Research papers and owner-coined architecture labels are kept distinct from executable software.

| Name/reference | Recovery provenance | Current qualification |
| --- | --- | --- |
| ClosePaw | Root successful PersonalContext recovery; phone localhost service previously reported | unverified current installation |
| PhoneCLAW | Root successful PersonalContext recovery; Android actions retained concept | unverified current installation |
| OpenClawAndroid | Root successful PersonalContext recovery; exact upstream identity not resolved | unverified current installation |
| GStack | Root successful PersonalContext recovery; exact repository ambiguous | unverified current installation |
| [Grok](https://grok.com/) | Supplied conversation paid Council seat; live adapter unverified | unverified current installation |
| [Gemini](https://gemini.google.com/) | Supplied conversation paid Council seat; live adapter unverified | unverified current installation |
| [Ollama](https://ollama.com/) | Supplied conversation local inference seat; model availability must be checked | unverified current installation |
| [Perplexity](https://www.perplexity.ai/) | Supplied conversation paid Council seat; live adapter unverified | unverified current installation |
| [ChatGPT](https://chatgpt.com/) | Supplied conversation paid Council seat; current Work interface active | unverified current installation |
| [A2X](https://a2x.sh) | Retained source-group occurrence25 | unverified current installation |
| [@a2x/sdk](https://www.npmjs.com/package/@a2x/sdk) | Retained source-group occurrence28 | unverified current installation |
| [A2X-registry](https://github.com/Weizheng96/A2X-registry) | Retained source-group occurrence27 | unverified current installation |
| [x2x](https://github.com/dottedmag/x2x) | Retained source-group occurrence31; X11 keyboard/mouse sharing is a different function | unverified current installation |
| [openJiuwen agent-protocol](https://github.com/openJiuwen-ai/agent-protocol) | Retained source-group occurrence23; prior A4P host tests retained | unverified current installation |
| [bootstrap-ai-coding](https://github.com/koudis/bootstrap-ai-coding) | Retained source-group occurrence24; Docker bootstrap not deployed | unverified current installation |
| [easy-agent](https://github.com/ConardLi/easy-agent) | Retained source-group occurrence26 | unverified current installation |
| [silica-core](https://github.com/kiycoh/silica-core) | Retained source-group occurrence33; prior lexical index probe | unverified current installation |
| [ORION](https://github.com/L-N-X-1/ORION) | Retained source-group occurrence35 | unverified current installation |
| [MonkeyCode](https://github.com/chaitin/MonkeyCode) | Retained source-group occurrence36 | unverified current installation |
| [CORE](https://arxiv.org/abs/2601.02201) | Retained source-group occurrence39 research paper | unverified current installation |
| [CoRe-Code](https://arxiv.org/abs/2605.24812) | Retained source-group occurrence41 research paper | unverified current installation |
| [daily.dev](https://docs.daily.dev/) | Original screenshots + retained source-group; developer content/API/MCP | unverified current installation |
| [TwinStack](https://devpost.com/software/pairops) | Retained screenshot match; other same-name websites not equivalent | unverified current installation |
| [GenSpark](https://www.genspark.ai/) | User explicitly requested donor cross-reference; no integration verified | unverified current installation |
| [MCP](https://modelcontextprotocol.io/) | RSI report tool/resource protocol | unverified current installation |
| [A2A](https://a2a-protocol.org/v1.0.1/specification/) | RSI report agent delegation protocol, not durable full-history guarantee | unverified current installation |
| [CloudEvents](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md) | RSI report event envelope | unverified current installation |
| [Agent Skills](https://agentskills.io/specification) | RSI report portable SKILL.md format | unverified current installation |
| [OpenTelemetry GenAI](https://github.com/open-telemetry/semantic-conventions-genai) | RSI report instrumentation conventions | unverified current installation |
| [R2 Flow](https://github.com/beita6969/r2flow) | RSI report research-only candidate | unverified current installation |
| [AIDE2](https://arxiv.org/html/2609.26457v1) | RSI report research-only candidate | unverified current installation |
| [Mendel Gödel Machine](https://arxiv.org/html/2608.07645v1) | RSI report research-only candidate | unverified current installation |
| [Hyperagents](https://arxiv.org/html/2603.19461v1) | RSI report research-only candidate | unverified current installation |
| [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) | RSI report research-only candidate | unverified current installation |
| [Red Queen Gödel Machine](https://arxiv.org/abs/2606.26294) | RSI report research-only candidate | unverified current installation |
| [ACE / Agentic Context Engineering](https://arxiv.org/abs/2510.04618) | RSI report evolving playbooks research | unverified current installation |
| [RSIAgent](https://arxiv.org/abs/2609.15364) | RSI report research-only candidate | unverified current installation |
| [Agent Lightning](https://arxiv.org/abs/2608.17528) | RSI report model post-training research | unverified current installation |
| [SERA](https://arxiv.org/abs/2610.04902) | RSI report recursive evaluation research | unverified current installation |
| MySTROW | Owner proprietary workspace role/brand, not an installed external program | unverified current installation |
| ThreadMerge | Owner definition: ThreadLock output | unverified current installation |
| MindMeld | Owner definition: Centralized Brain Hub | unverified current installation |
| StateStack / Hey Stack | Owner stack/voice-control concept; end-to-end stack mutation unverified | unverified current installation |
| FabricPAL / ProPAL | Owner Program-Aided Language Models architecture/product definitions | unverified current installation |
| HyperHydra / DynaMoE Duo | Owner multi-model/two-phone naming concepts | unverified current installation |
| Commandroid Duo / App Duo | Owner two-phone Council concept | unverified current installation |
| Co-missioner | User named concierge/mission persona; upstream identity unresolved | unverified current installation |
| TerMac / TerMob / TerMax / Termular | User supplied labels; exact upstream program identities unresolved | unverified current installation |
| P-Mobile | User supplied label; exact upstream program identity unresolved | unverified current installation |
| [Moatbook / Moltbook](https://www.moltbook.com) | MySTROW report conditional identification, not confirmed rename | unverified current installation |
| [Hacker News API](https://github.com/HackerNews/API) | MySTROW report community intake reference | unverified current installation |
| [YC co-founder matching](https://www.ycombinator.com/cofounder-matching) | MySTROW report optional approved-user matching module | unverified current installation |
| [Kubernetes](https://kubernetes.io/docs/concepts/architecture/) | Retained source-group; phone cluster deployment unverified | unverified current installation |
| [pinguarmy/ai-chat-exporter](https://github.com/pinguarmy/ai-chat-exporter) | Root successful Personal Context recovery; current primary README checked: browser extension, bounded scheduled Markdown while Chrome/extension alive; not installed | unverified current installation |
| [sisodiabhumca/AI-Exporter](https://github.com/sisodiabhumca/AI-Exporter) | Root successful Personal Context recovery; current primary README checked: compatible-browser bulk/selective/project exports; not installed or account-export tested | unverified current installation |
| [claude-call](https://github.com/caiovicentino/claude-call) | Root successful Personal Context recovery and current primary repository; voice donor not installed; existing agentctl uses different speech/TTS path | unverified current installation |
| [Open WebUI](https://docs.openwebui.com/features/chat-conversations/data-controls/import-export/) | Supplied current source intake entries1/21/23; import/export platform not target-installed | unverified current installation |
| [LibreChat](https://www.librechat.ai/docs/features/import_convos) | Supplied current source intake entries2/3; import/export platform not target-installed | unverified current installation |
| [TypingMind](https://docs.typingmind.com/feature-list) | Supplied current source intake entries4/5/15; platform not target-installed | unverified current installation |
| [ChatHub](https://chathub.gg/) | Supplied current source intake entry6; platform not target-installed | unverified current installation |
| [LLMnesia](https://www.llmnesia.com/compare/llmnesia-vs-chathub) | Supplied current source intake entry7; vendor comparison, not qualification evidence | unverified current installation |
| [Termux:API](https://github.com/termux/termux-api) | Supplied current source intake entry9; existing speech/TTS commands used by agentctl; whole APK capability set not audited | unverified current installation |
| [guysoft/opencode-termux](https://github.com/guysoft/opencode-termux) | Supplied current source intake entry10; stable packaging candidate0.2.1 app1.17.9; no fallback install; existing backend is1.18.23 | unverified current installation |
| [@nemoobc/opencode-termux](https://npm.io/package/@nemoobc/opencode-termux) | Supplied current source intake entry17; package directory reference, upstream identity/runtime qualification pending | unverified current installation |
| [Termux-DeepSpeech](https://github.com/T-vK/Termux-DeepSpeech) | Supplied current source intake entry25; retained donor reference, no installation | unverified current installation |
| [eSpeak](https://termux.achik.us/espeak-command-line-text-to-speech-tool/) | Supplied current source intake entry29; third-party guide reference, no target qualification | unverified current installation |

## Decisions recovered from the available record

- Baseline is the requested shared engineering monorepo; product repositories still require independent deployment verification.
- ThreadMerge is ThreadLock's output; MindMeld is the centralized brain hub. Progressive context refresh should retain source chronology and per-instance application receipts.
- Multiple same-model instances and multiple model families are allowed by the owner concept. Delivered, applied, and acknowledged context are separate states; a notification or ping is insufficient proof that a model consumed a thread.
- FabricPAL means Fabric plus Program-Aided Language Models. Executable programs perform scoped deterministic work; the surrounding harness supplies evidence and admission.
- Proposed RSI progression is durable capture and synchronization, tested skill/prompt improvement, then independently evaluated harness/meta-improvement. Factorial amplification and general capability gains remain hypotheses to measure.
- MySTROW remains the owner's proprietary workspace. Optional collaborator/co-founder matching modules were discussed; there is no recovered 400-project inventory or authorization for public posting/invitations.

## Fresh root observations at 19:49Z

- Existing OpenCode 1.18.23 passed doctor and a synthetic one-session import/export through its existing glibc layer. Provider authentication remains unknown; Codex separately remains signed out.
- agentctl voice is installed and passed 16 host/phone fixture tests. Live microphone and TTS audibility remain untested. See `docs/agentctl-termux.md`.
- Source Harvester 6336337 is active but contains only a single gateway webhook, with no downstream collection/storage modules. BotCaterpillar 6179008 is active on-demand with two OpenAI API steps. Both showed zero queried runs for September 29–October 13. Active is not equivalent to successful automated harvesting. No scenario was triggered.
- PokeClaw 0.7.1 APK download has a verified SHA256; no installation, Accessibility grant, launch or model download occurred.
- Opera currently reports UNAVAILABLE and requires Allow AI connection; no active browser connection exists after reauthentication.
- The SharePoint connection exposes two owner-only StateStack items in personal OneDrive. An organizational team SharePoint integration is not established.
- Root's latest Personal Context search recovered three exporter repositories plus claude-call. Compatible-browser installation and actual exports remain pending. The supplied 30-source intake is preserved in `knowledge/operator/source-links-current-intake-20261013.md`; two of the reported 32 entries remain unrecovered.

## Handoff and limits

Machine-readable catalog: `knowledge/operator/council-software-catalog-20261013.json`. Complete advertised-tool metadata: `knowledge/operator/tool-inventory-20261013.json`. Both use `platformula.operator-inventory.v1` for the private operator UI.

The operator UI should support full-text search, select/copy and download of the inventory; it must preserve status/evidence rather than show every advertised tool as connected. Private provider exports and credentials must remain outside public website assets and Git. No account-security enrollment, hardware-key purchase, paid model generation, public posting, or private transcript publication was performed by this worker.

Root runtime evidence is attributed to root's current tool stream. It is not an external SignedReceipt. Local unsigned hydration establishes file-hash traversal, not full-history recovery or semantic comprehension. Root's fresh 19:49Z report records 64/64 authenticated Vercel checks and 49/49 anonymous HTTP blocks. The private operator previously showed 1,312 records and passed cookie refresh, reload and saved-stack checks; the expanded catalog requires its own refreshed record-count check. Remaining gates: second-phone remote-control/worker-consumption verification, genuine account export ingestion, missing provider authentication/Join key, and verified customer end-to-end behavior.
