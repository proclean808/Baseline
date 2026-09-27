# Baseline runtime: Hermes Agent

Upstream: https://github.com/NousResearch/hermes-agent
Pinned Git submodule: `vendor/hermes-agent` at `e98be8a328050f1fc978fa4f0f27614801183c56`.
License: upstream MIT. This is a pinned upstream checkout, **not a fork** of the upstream repository.

## One runtime, one acceptance chain

1. **CLI connection.** Hermes has a native, optional Codex app-server runtime using JSON-RPC over a subprocess's stdio. In a Hermes CLI session, `/codex-runtime codex_app_server` enables it for the next session after verifying the `codex` executable and migrating MCP/plugin configuration. It is not a connection to an already open hosted ChatGPT conversation. Claude, Gemini, Grok, and local models may run through Hermes providers where credentials and model routes are configured; vendor CLI binaries remain separate adapters until specifically verified.
2. **Wake trigger.** Hermes Gateway runs its built-in cron/dispatch engine. A signed webhook can fire an existing job immediately. A queued email by itself is not a live wake path; a mail receiver must feed an authorized webhook or queue. `hermes gateway run` must actually be alive on the target device or a server.
3. **Hydration.** Hermes loads Baseline's `AGENTS.md` when started in the repo, and a cron job with `--workdir /absolute/path/to/Baseline` loads project context. This is static prompt context. Baseline's fresh `git pull --ff-only` + bounded `agent-entry.py` is **not automatically invoked by stock Hermes**. Its `pre_llm_call` shell hook injects context but fails open on timeout/error, so it cannot enforce our mandatory fail-closed entry. Until an upstream/forked dispatcher gate is implemented and verified, launch through a wrapper that runs `agent-entry.py` before invoking Hermes, and block unattended jobs that bypass the wrapper.
4. **Agent-to-agent.** Hermes ships A2A v1.0: Agent Card, JSON-RPC `SendMessage`, task status, SSE, audit log, and bearer-token transport. Test two independent Hermes processes on separate phones; a Git mailbox remains a slower durable evidence channel.
5. **Trace.** Hermes Kanban has a board, task event stream, worker logs and runs. Baseline's `state/trace/` is the source-linked receipt layer. The Kanban dashboard must remain bound to localhost unless protected.

## Checkout and device acceptance

```bash
cd ~/Baseline
git pull --ff-only
git submodule update --init --depth 1 vendor/hermes-agent
git -C vendor/hermes-agent rev-parse HEAD
python3 scripts/agent-entry.py --agent codex
```

Expected submodule HEAD: `e98be8a328050f1fc978fa4f0f27614801183c56`. For S26/S25 Termux installation use Hermes' signed APT repository and verify its published signing-key fingerprint before `pkg install hermes-agent`; the source submodule itself is not an installed executable. On Termux the documented Gateway command is `hermes gateway run`; Android can still terminate the background process. Check `command -v hermes` and `hermes gateway status` on the actual device, then local A2A card and a signed cross-device task. Do not mark these gates passed from desktop/sandbox tests.

## Upstream implementation references

- Termux package: https://hermes-agent.nousresearch.com/docs/getting-started/termux
- Codex app-server runtime: https://hermes-agent.nousresearch.com/docs/user-guide/features/codex-app-server-runtime
- Cron and external wake: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron
- Webhook signature and job trigger: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/webhooks
- A2A transport: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/a2a
- Context-file loading: https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files
- Hook failure semantics: https://hermes-agent.nousresearch.com/docs/user-guide/features/hooks
- Kanban task trace: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban

## Evidence now

- Upstream HEAD and pinned gitlink: checked against GitHub.
- Local Baseline CLI hydration and Git trace handoff: tested in separate temporary checkouts.
- Hermes installed on S26/S25: **blocked/unverified**; S26 device bridge offline and shell connectors error.
- Live wake, actual Codex app-server, A2A between phones, and fail-closed dispatcher hydration: **unverified**.
