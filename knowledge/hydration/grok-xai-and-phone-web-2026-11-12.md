# PlatFormula.One — Grok / xAI Hydration Register
Date: 2026-11-12 (America/Los_Angeles)
Status: SOURCE-VERIFIED documentation and repository inventory; NOT an installation or end-to-end acceptance receipt
Owner: PlatFormula.One
Purpose: Reusable operational hydration for subsequent model/agent sessions. Refresh against official upstream docs before changing code.

## Source priority and epistemic contract
1. Official current vendor docs = API behavior, availability and costs; verify version and availability per key.
2. Actual source files in proclean808 = existing implementation and design intent (not proof of deployment).
3. Runtime checks/dated acceptance receipts = execution truth. Avoid conflating documented, installed, reachable, authenticated, executed and verified.
4. Never copy credentials or personally identifying secrets into this register.
5. This file is an index and integration decision log, NOT a cached full copy of all third-party docs.

## Grok / xAI — canonical upstream
- Overview: https://docs.x.ai/overview
- Quickstart: https://docs.x.ai/developers/quickstart
- Models/pricing: https://docs.x.ai/developers/models
- REST inference API: https://docs.x.ai/developers/rest-api-reference/inference
- Model list endpoint: GET https://api.x.ai/v1/models (requires owner API key; reflects available models).
- Tools/function calling: https://docs.x.ai/developers/tools/overview
- Realtime voice reference: https://docs.x.ai/developers/rest-api-reference/inference/voice
- WebRTC browser voice agent example: https://docs.x.ai/cookbook/examples/voice-agent-webrtc
- Files/reference: https://docs.x.ai/developers/rest-api-reference/files
- Regions: https://docs.x.ai/developers/advanced-api-usage/regions

### Officially documented implementation facts, checked 2026-11-12
- REST API base: https://api.x.ai/v1 ; bearer API key must remain on server.
- Official example uses Responses API POST /v1/responses; OpenAI-compatible clients can specify the xAI endpoint.
- Current docs describe grok-4.7; do not assume older grok-4.5 instructions in project skills remain current. Resolve model ID from current models endpoint before deployment.
- Realtime duplex voice: wss://api.x.ai/v1/realtime. Browser clients can use ephemeral client secrets rather than receiving owner API keys.
- WebRTC cookbook: browser WebRTC client -> Node relay -> xAI realtime WebSocket; sample is explicitly NOT production-hardened.
- Built-in tool calls and customer-defined function calling are distinct; a model tool proposal is not execution authorization.
- Files API allows attachment/collections, but uploaded files are not proof of durable application execution state.
- xAI API usage and subscription/OAuth access are distinct authentication paths. Test actual account privileges. The documentation provides current public list prices; check prices before billing decisions.

## Existing owned implementations and contracts
| Project/path | Purpose | Status interpretation |
|---|---|---|
| https://github.com/proclean808/BlackWing/blob/main/README.md | Hermes + xai-oauth onboarding; Obsidian MCP; Android/Termux dashboard | Documented configuration, not device acceptance |
| https://github.com/proclean808/BlackWing/blob/main/src/lib/speak.ts | Server-side XAI_API_KEY -> /v1/tts, audio cache/error handling | Actual code; deployment key and successful response unverified |
| https://github.com/proclean808/OpenGrox/blob/main/memory/PRD.md | Voice-first multi-model Android Droid-MCP; command verification | PRD reports prior development tests; live target handset acceptance remains P0 |
| https://github.com/proclean808/OpenGrox/blob/main/web/src/lib/opengrox/engine.server.ts | Server-side xAI chat completions integration | Actual source; inspect dependencies/runtime before claiming live |
| https://github.com/proclean808/Whisper-v2-AI-Scream/blob/main/.grok/skills/xai-api/SKILL.md | Grok Build environment's xAI integration instructions | Older model references; specific to that host; not portable authority |
| https://github.com/proclean808/Whisper-v2-AI-Scream/blob/main/AGENTS.md | Grok Build sandbox, auth/data/skills/deploy conventions | Host-specific; apply only to Grok Builder workspaces |
| https://github.com/proclean808/connectabot/blob/main/README.md | Owner-mediated Bluetooth audio-sink concept | Explicitly not a direct bot-to-bot network endpoint |
| https://github.com/proclean808/convolo-plane/blob/main/README.md | Alpha/Beta phone plane and audio handoff | Bluetooth delivery scripts contain TODO; do not mark verified |
| https://github.com/proclean808/PhoneCLAW/blob/main/memory/PRD.md | Android-local Termux gateway, llama.cpp, approvals | Container tests reported; handset acceptance separate |
| https://github.com/proclean808/platformula-one-live/blob/master/client/src/App.tsx | Canonical website router; /, /workspace, /phoneclaw etc. | Existing website source |
| https://github.com/proclean808/Baseline/blob/main/README.md | Control plane, Logic Lattice, Evidence Ledger | Governance source of truth |

## Immediate website-to-phone architecture
Browser at platformula.one (HTTPS)
 -> authenticated application session
 -> realtime voice/text relay (WebRTC/WebSocket as appropriate; no long-lived key in browser)
 -> model adapter (xAI Grok API or on-device llama.cpp)
 -> Logic Lattice policy gate
 -> PhoneCLAW scoped device command channel
 -> independently verified action and evidence receipt
 -> result on the same browser session.

Keep phone session state (identity, task, checkpoint, idempotency, last verified action, expiry) separate from Bluetooth or audio transport state. Audio casting is not automatically a routable internet API. Do not publish raw ADB, Termux shell, or unprotected phone-local ports.

### Critical acceptance tests (not yet claimed)
- Real website login and capability authorization.
- Browser -> selected model -> phone action command -> postcondition verification -> site receipt.
- Voice round trip on a real browser and documented latency, reconnect behavior.
- One phone disconnects while the other remains available.
- Session resumes from a stored checkpoint after transport interruption.
- Explicit offline/UNKNOWN for unverified unavailable endpoints.
- Scope/expense limits for public visitors invoking paid xAI APIs.

## Hydration protocol for new sessions
1. Read this file and Baseline README first.
2. Read current platformula-one-live routes and PhoneCLAW PRD.
3. Select relevant donor integration from the table, fetch its actual file, then check the official upstream link.
4. Query real deployment and physical endpoint status before asserting anything is online.
5. Append a dated source/verification receipt after material implementation; never update status on description alone.
6. For other products (Claude, Gemini, ChatGPT, Vercel, Shizuku, Hermes, etc.), extend this register with an individual official-docs + owned-code + live-verification section. Do not assume these are already hydrated by this first Grok pass.

## Open items
- Grok runtime authentication method: xai-oauth (Hermes) vs owner API key; must be verified separately.
- Current xAI API models permitted to the owner: NOT queried.
- Realtime xAI ephemeral-secret issuance endpoint implementation: NOT deployed/verified.
- Website -> Galaxy device action over public internet: NOT accepted.
- Physical S25/S26 pairing identity: not independently verified in this audit.
- Backup mirrors to both phones / Google Drive / Microsoft OneDrive: NOT yet verified.
