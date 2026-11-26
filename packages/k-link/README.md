# K-Link P0
Node.js 22+; no dependencies for local session API.

```sh
export KLINK_TOKEN=$(openssl rand -hex 32)
node packages/k-link/server.mjs
```
In another terminal with the same token:
```sh
curl http://127.0.0.1:8787/health
curl -X POST -H "Authorization: Bearer $KLINK_TOKEN" http://127.0.0.1:8787/sessions
```
POST to /sessions/{id} with JSON stage and input, first ingest then plan. Execute and verify intentionally return 503 until real adapters exist. State is in memory, not durable. No public exposure supported. Shared bearer token is development-only. Upstream candidate: https://github.com/kernel/browser-loop (not yet incorporated). LiveKit and model providers not configured. No patent or license change implied.
