# Council and Phone Operations Playbook — 2026-09-30

Status: WORKING FOUNDATION; Council is not green. Canonical state: `proclean808/Baseline`.

## What is working now

- Baseline startup hydration is installed for Codex and Claude Code. It locates the repo, validates required files, records repository state, and injects bounded context. Cold start outside Baseline fails closed.
- Five S26 worker worktrees exist: `codex-integrator`, `claude-reviewer`, `gemini-researcher`, `grok-critic`, `perplexity-researcher`. Each has its own branch and CWD. They share Git objects and are not security sandboxes.
- Alpha (S26) and Beta (S25) share `PlatFormula-Council` through Syncthing. A schema-v1 ping with `action_grant:none` crosses Alpha→Beta; Beta writes a deduplicated ACK/BLOCKED receipt and syncs it back. This proves file tree visibility and a narrow two-phone event loop, not arbitrary remote control.
- `ask-llm` MCP initializes on Alpha through a Termux wrapper. Tool discovery and doctor pass. Authenticated frontier calls, a member quorum, and Council relay are still unproven.
- `orchestrator` upstream `5bc35eb1432dafe2f49faaf80a900c7a2af0c336` is MIT and useful donor research. Its S26 test run had 2 failures in 446 tests and auth inference misclassified Grok; do not use it for live routing yet.
- MonkeySSH is installed on both phones but is only an SSH/SFTP/terminal client in current configuration. No SSH host/key provisioning was verified. Syncthing, not MonkeySSH, currently supplies the shared file tree.

## Operating model

1. A trigger creates a task envelope with task ID, repo, branch/worktree, requested role, included/excluded members, deadline, action grants, and input digest.
2. The dispatcher hydrates Baseline and writes ENTRY/DISCOVERY before starting workers. Missing repo, invalid envelope, or missing evidence destination means BLOCKED.
3. Each member receives the same task summary plus a role-specific brief and its own worktree. It returns a proposal/artifact and receipt; members never inherit another worker's unreviewed write authority.
4. Council compares outputs, records dissent and provenance, then Logic Lattice applies the action policy. Writes, external messages, deployments, and irreversible actions require the relevant grant.
5. The runner verifies the artifact and tests, writes VERIFY/COMMIT/EXIT receipts, commits evidence, and checks the remote blob/commit. A phone notification is a wake-up hint; task envelopes and receipts are the durable truth.

## Triggers and phone roles

- Start with reliable triggers: manual `council-start`, a scheduled workflow, or a GitHub event. Each must call the same dispatcher and ledger contract.
- Android phone-call, SMS, and voice triggers belong in Automate/Tasker/AutoVoice only after an explicit, local flow test. Emit a sanitized event envelope to the shared folder; never put call audio, OAuth tokens, or raw message contents into shared sync by default.
- Alpha is currently the coordinator/dispatcher test host. Beta is a participant/receipt worker. A phone role may change only in the envelope; device identity is recorded separately.
- Termux services and Syncthing have runit service entries. Reboot/battery survival and Android boot automation remain untested. Do not call the phone-trigger gate green until reboot, trigger, ACK, and recovery are each read back.

## Worker provisioning checklist

For each member, create one role brief, one Git worktree/branch, one capability manifest, and one verification command. Run `node scripts/hydrate.mjs` from that worktree and confirm the branch/commit in the output. Keep credentials in the member's native account store; do not copy credentials between worktrees or devices. Mark provider status `unknown` until its native CLI auth check and bounded live smoke call both pass. Providers presently requiring owner sign-in or compatibility work are Claude, Codex, Grok, and Google; Ollama on this S26 was too slow for interactive use. Perplexity can be called through its MCP/API integration only after verifying the connected account and billing route; do not assume a Pro subscription covers API usage.

## Donor selection and reuse

Use n8n for durable event triggers, explicit branches, retries, schedules, approvals, and observable execution history; keep its workflows as callable tools rather than embedding credentials into agent prompts. Use small role-specific adapters for providers. Use Git worktrees for parallel edits. Keep the Android ping watcher as a narrow, low-risk test fixture. Qualify any donor by pinning a revision, reading its license, running upstream tests on the target, checking native auth honestly, then a bounded call and a relay test. Do not label installation or MCP tool listing as a successful Council call.

## PlatFormula.One product page research notes

The current crawled `www.platformula.one` landing page contains only the PlatFormula.One name, a one-line positioning claim, and a link to `platformula-one.manus.space`; the richer Manus site was not inspected in this pass. The site needs a single clear promise, a visible first action, a working sample, and proof of what happens after the user acts.

Current official builder/automation pages sell outcomes and show a route to completion: Lovable frames idea-to-working app and full-stack infrastructure; Bolt emphasizes prompting, running, editing, deploying and built-in cloud; v0 says it creates working full-stack applications and deploys on Vercel; Replit sells the Agent handling coordination through execution; n8n combines agents with inspectable workflows, integrations, approvals, and execution logs. Adopt the clarity pattern, not unsupported feature claims: one sentence for the buyer/outcome, a short three-step process, one real example, visible status/evidence, and a clear CTA. Distinguish the accelerator catalog from the Council/orchestration product.

## Acceptance gates still open

- Restore and verify Beta RDM control channel; inspect both shared folder trees from both phones.
- Test Termux services after reboot and a local Automate event flowing into an envelope/receipt. Keep external-action grant `none` for the first trigger test.
- Verify native authentication and one bounded response for each intended Council provider, including Perplexity and local-model candidates.
- Run a three-member relay with explicit membership, timeouts, transcript, dissent capture, and durable evidence. Do not mark Council green without usable responses from the declared quorum.
- Decide isolated containers/VMs vs worktrees before claiming security isolation.
- Inspect `platformula-one.manus.space`, then inventory the existing PlatFormula.One app and write a source-backed page/flow specification before changing production UI.

## Primary references checked 2026-09-30

- n8n AI workflows, approvals, integrations, traceability: https://n8n.io/ai/ and https://n8n.io/
- n8n Agents: channels/triggers, tools, skills, memory, sessions, approvals: https://blog.n8n.io/introducing-n8n-agents/
- Lovable AI app builder: https://lovable.dev/
- Bolt app builder and quickstart: https://bolt.new/use-cases/ai-app-builder and https://support.bolt.new/building/quickstart
- v0 app/docs: https://v0.build/ and https://v0.app/docs
- Replit app builder: https://replit.com/usecases
- Android shared storage and Termux: https://github.com/termux/termux-app#storage
- Baseline canonical ledger contract: `evidence/ledger/README.md`


## S26 repository and Vercel inventory — 2026-09-30

Read-only inventory found these Git checkout directories under Termux home: `.openclaw-hub`, `Apktool`, `Baseline`, `ClaraVerse`, `Lean.Brokerages.Template`, `OpenGrox`, `PCAPdroid`, `Platformula`, `chatbox`, `droidclaw`, `hermes-agent`, `llama-kotlin-android`, `llm-council`, `llm-council-bash`, `local-multi-llm`, `localmcpcoder`, `modular`, `sessions`. This is a discovery list, not a claim that every directory is a monorepo or an active product. Most inspected roots had an origin URL and clean status. `droidclaw`, `local-multi-llm`, and `localmcpcoder` each showed one local change. `Platformula` had 20 status entries, no resolvable HEAD, and no reported origin; preserve it and inspect its Git metadata before any repair or reset.

Baseline is the only repo with five verified member worktrees at this checkpoint. Do not multiply worktrees into all discovered repos yet. First classify each repo as canonical app, donor, archive, or device tooling; identify its upstream, dirty state, build/test commands, secrets boundary, and project owner. Then use the same reviewed worker template for the active app repos.

The connected Vercel team inventory lists 20 projects. Eight names appear PF1-related: `platformula-autopilot`, `platformula1-v2`, `plat-formula-one`, `plat-formula-one-4pb4`, `plat-formula-one-px9m`, `v0-platformula1`, `v0-platformulaone`, and `project-plrs3`. The connector reports `live:false` for every one inspected; latest deployments may say READY while their target is null, and some projects have SSO protection. `platformula-autopilot` reports framework Python; `plat-formula-one-4pb4` and `plat-formula-one-px9m` report Next.js; `v0-platformula1` reports Vite. These fields do not establish the canonical Git repo, production domain, or deployment intent. Do not deploy or alter domains until the project-to-repository-to-domain map is verified.

Current public `www.platformula.one` crawl exposes a short founder-intelligence claim and links to `platformula-one.manus.space`. The Manus app URL was inaccessible to the read-only crawler in this pass. Therefore inspect the app in an authenticated browser and compare it against the Vercel project inventory before selecting the canonical web app.

## Vercel billing correction — verified 2026-09-30

Gmail message `1a0ed91f98f3e70e` from `notifications@vercel.com` to `proclean808@gmail.com`, timestamp 2026-09-29 14:29:21 UTC, says Vercel found Speed Insights Plus enabled on one project while billing zero projects. Vercel states that it will begin billing an additional $10/month at the next billing cycle, with no retroactive charge, and says the feature can be downgraded before cycle end. This is a Vercel billing correction, not evidence that Codex Work enabled the feature. The email does not identify the project or who enabled it. Current project-list/get-project connector results do not expose the Speed Insights Plus flag. No Vercel setting was changed. Treat the add-on as ENABLED / project UNKNOWN / upcoming +$10 monthly until verified in the Vercel dashboard or billing record.

The same user-provided screenshot displays a separate Builder.io GitHub OAuth alert for the `proclean808` account at 2026-09-29 20:18 PDT. Authorization provenance and intent have not been checked. Do not infer compromise or revoke without owner verification.


## Service summary hydration — verified 2026-09-30T21:49:44.126Z

Hydration dynamically selects the newest dated service summary in knowledge/operations/service-summary-YYYY-MM-DD.md, includes its path/digest in the receipt, and injects up to 5,000 characters into Codex/Claude SessionStart. Missing summary blocks hydration. Direct Codex hook payload and Claude Code --init-only SessionStart both injected the current service summary on Alpha. ChatGPT Work has no repository SessionStart hook exposed here; Work hydration remains an explicit step. Session-close summary generation still needs a reviewed writer and cold-start test.
