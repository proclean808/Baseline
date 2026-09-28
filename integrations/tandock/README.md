# TanDock execution architecture (draft)

Status: DESIGN ONLY. No Docker Compose host, Android endpoints, live model routes, or phone-to-phone file transfer has been verified.

## Runtime placement

- **Control plane:** TanStack Start UI with server routes for task creation, device status, evidence, and review. The same authenticated workspace is visible from S26 and S25.
- **Compose host:** A supported Linux host runs the API, task queue, database, object store, model router, and optional Hermes Gateway. Pin images by digest before deployment. Compose does not run natively in ordinary unrooted Android Termux.
- **Phone endpoints:** Each phone has a stable device ID and an Android/Termux worker. A phone connects outbound to the control plane, obtains only tasks addressed to it, executes with its own tool grants, and uploads result and evidence. A synced app conversation alone does not grant local filesystem or shell access.
- **Model layer:** A versioned provider registry exposes bounded model capabilities (Grok, Codex, Claude, Gemini, local inference). Providers propose typed actions; the model does not directly commit side effects. Voice is an optional input/output adapter into the same task API.
- **Orchestrator:** A structured LLM may decompose a user request into candidate tasks. Deterministic policy, not model prose, chooses owner, capabilities, preconditions, and whether a task can execute.

## SpinDrift voice control plane: EddyGPT anti-drift brake

`../spindrift/eddy_gpt_gate.py` is a deterministic voice-to-proposal gate. Given a JSON envelope, it checks a transcript hash, a verbatim anchor from that transcript, one explicit target device and capability, current Baseline Git HEAD and briefing hash, and a bounded loop fingerprint. It prints `BLOCKED` (exit 2) or `PROPOSAL_ONLY` (exit 0), always with `execution_authority: NONE`. It has no microphone, voice model, device transport, task queue, or authorization binding yet. A voice adapter must supply the transcript and authenticated origin; a separate Lattice authority must authorize execution. The string anchor is a provenance check, not semantic proof that the model interpreted the user correctly. The caller must persist `prior_fingerprints` outside the model for replay detection.

Example once a voice adapter supplies a real envelope: `python3 integrations/spindrift/eddy_gpt_gate.py --input envelope.json --repo .`. Regression checks: `python3 -m unittest discover -s integrations/spindrift -p 'test_*.py' -v`.

## Task contract

Every task carries `task_id`, `idempotency_key`, `origin_session`, `target_device_id`, `owner_agent_id`, `capability`, `input_ref`, `base_state_version`, `deadline`, and `policy_version`. Its state moves through `OBSERVED -> PROPOSED -> AUTHORIZED -> CLAIMED -> EXECUTED -> VERIFIED -> COMMITTED`; `BLOCKED`, `FAILED`, and `EXPIRED` are terminal until a new authorized attempt is created. A device claims a task with a lease and an atomic version check. The same idempotency key never executes twice. A handoff creates a new task with an explicit parent; it does not recursively forward the same task.

## Gates

1. **Hydration:** Fetch current Baseline commit, bounded assignment, and policy; fail closed if stale or unavailable. The stock Hermes pre-LLM hook fails open, so it cannot satisfy this gate without a verified dispatcher/wrapper.
2. **Authorization:** Lattice checks identity, device capability, target path, policy, user grant, freshness, and preconditions. Tool access alone is not authority.
3. **CI:** For code changes, build and static checks run on the candidate SHA; smoke test the affected API and UI route; package an immutable artifact.
4. **CD:** A signed release manifest identifies the artifact digest, minimum app version, target devices, and rollback version. Each phone reports install and health receipts independently. No auto-promote from a passing build alone.
5. **Execution:** Device acknowledges the lease, executes, returns signed evidence including input hash, output hash, device ID, timestamps, and tool exit status.
6. **Verification:** A separate verifier checks expected postconditions and marks the task verified. Canonical merge follows the existing Baseline SignedReceipt rule.
7. **Recursive Feedback Loops (FLs):** A versioned observation or verified result may trigger an evaluator that compares actual versus expected state and proposes the next bounded task. Each iteration receives a new task ID and parent ID and must pass gates 1–6 independently. Persist iteration count, budget, deadline, state version, and termination reason. Stop at the goal, a blocker, unchanged state, stale evidence, budget limit, repeated task fingerprint, or explicit user stop. A loop cannot authorize itself or retry an ambiguous side effect. `RSI` remains undefined in the supplied phrase; it is not assumed to mean a trading indicator.

## File transfer

The sending phone selects a file, hashes it, and uploads encrypted chunks to the object store or opens an authenticated peer transport. The receiving phone downloads, verifies hash and length, and records a receipt before exposing the file to another Android app through a content URI with a scoped permission grant. The same app account does not make local Termux paths identical on two devices. Never put files, tokens, or secrets directly in the Git task ledger.

## Acceptance demonstration

- Open the same TanDock workspace on both phones and observe one task ID on both.
- Address a `hello` task to S25 from S26; only S25 claims it; S26 sees the signed result.
- Retry the same task ID and verify no second execution.
- Disconnect S25 and verify the task remains queued or expires visibly, with no false success.
- Send a non-sensitive test file S26 to S25; verify byte-for-byte hash and receipt, then reverse direction.
- Propose a code edit and capture CI, candidate SHA, deployment manifest, phone health checks, and rollback proof.
- Demonstrate that stale hydration, denied capability, and failed verification each stop execution or commit.
- Run one feedback loop with an observed mismatch, one authorized corrective task, independent verification, and convergence; separately show repeated-state detection stops a loop without duplicate side effects.

References: https://tanstack.com/start/latest/docs/framework/react/guide/server-routes ; https://docs.docker.com/engine/install/ ; https://docs.docker.com/reference/compose-file/services/ ; https://developer.android.com/training/secure-file-sharing ; https://hermes-agent.nousresearch.com/docs/user-guide/features/hooks
