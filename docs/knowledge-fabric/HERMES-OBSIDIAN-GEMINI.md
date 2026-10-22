# Hermes + Obsidian × Gemini — Integration Contract

Status: research and design; not deployed. 2026-10-22.

## Separation of concerns
- Obsidian: Markdown knowledge vault and curated source-of-truth documents.
- Hermes: filesystem-based read/search/write agent, with separate bounded session memory.
- Gemini: model endpoint via adapter; version, authentication, and capabilities must be verified.
- CogHost: task router, agent hydration and scoped tool grants.
- Observability: append-only events, spans, device health, latency, costs, and signed receipts. Vault alone is not telemetry.

## Evidence-first pilot
1. Locate an existing vault; back up and scope a test subdirectory.
2. Check Hermes installation and active profile: `hermes doctor`, `hermes config env-path`, `hermes skills list`.
3. Set OBSIDIAN_VAULT_PATH in the correct Hermes profile (do not expose whole vault by default).
4. Create a disposable test note, read it back, and verify filesystem path and content hash.
5. Have an independently configured model adapter retrieve the same note, with source ID and version.
6. Require approved writes and record actor, timestamp, input hash, output hash, authorization and outcome.
7. Test simultaneous edits, offline node, stale context, denied permissions, replay, and recovery.

## Safety
Vault-path instructions are not filesystem security boundaries. Use restricted filesystem permissions or container mounts; exclude secrets. Do not auto-ingest raw chats without filtering and consent. GitHub stores reviewed specifications, not private vault contents.

## Sources
- https://juliangoldie.co.uk/hermes-obsidian-memory/
- https://hermes-agent.ai/blog/hermes-agent-obsidian-integration
- https://hermes-agent.ai/integrations/obsidian
- https://github.com/TmxjTmxj/hermes-obsidian-vault
