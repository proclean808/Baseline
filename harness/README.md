# Baseline executable continuity harness

Status: IMPLEMENTED / LOCAL TESTS PASS / HOST DEPLOYMENT PENDING.
This does not install hooks inside ChatGPT, change model memory, or enroll existing conversations.

The Git repository holds canonical contracts, source and admitted evidence. A single executor-owned
SQLite database holds ephemeral sessions, append-only hash-linked events, and per-work checkpoints.
All workers on that executor use the same database. SQLite transactions serialize writes and revision
checks reject stale session updates. Separate executors must not copy databases and call them synchronized.
Use an executor service for remote callers; no network service is included in this first increment.

## Entry

Use Python 3.10 or newer, no third-party packages. Obtain a fresh trusted checkout before entry.
The harness binds to local HEAD; it does not claim the remote is synchronized or pull on your behalf.

```bash
python3 harness/continuity.py --repo "$PWD" --db /trusted/runtime/baseline.db enter \
  --session unique-runtime-session --actor codex --work baseline-continuity \
  --opened-at 2026-10-02T09:49:08-07:00 --source harness/continuity.py
```

Supply the actual runtime opening timestamp, not the sample above. The result contains the opening
header, entry receipt, complete bounded source briefing and last checkpoint for the work ID.
The caller must render the header and deliver the briefing to the model before allowing commands.
Missing sources, absent Git HEAD, duplicate session IDs and invalid timestamps fail entry.
A receipt proves the harness read files, not that a model understood them.

## Execution boundary

`run --session ID --grant GRANT.json -- COMMAND ARG...` accepts only an exact argv grant.
The operator's trusted signer produces an HMAC-SHA256 signature over canonical JSON:
`json.dumps(body, sort_keys=True, separators=(',', ':'))`.
The body contains `id`, `session`, `argv` (string array), absolute `repo`, exact `head`, and
`expires` (offset-qualified ISO timestamp). Outer object: `{"body": BODY, "signature": HEX}`.
`BASELINE_GRANT_KEY` contains at least 32 random bytes encoded as hex and belongs only to the
trusted executor. The model must not receive that key or signer access. The child environment removes it.
This grant is a runtime command permission; it is not Baseline's canonical SignedReceipt.

Before launch, the harness checks entry freshness (one hour), source hashes, HEAD, signature,
command scope, expiry, replay ID and outstanding execution state. It commits EXECUTION_STARTED
before invoking the command without a shell. A normal return records exit code and output hashes.
Failure to observe a completed command leaves RUNNING and blocks new execution. An operator
must reconcile that execution from independent evidence; no automatic retry or recovery is provided.
Timeout does not imply rollback. Execution return code is not independent verification.

This is a command admission gate, not an OS sandbox. Install it behind the sole executor API,
remove direct model shell access, and keep the DB/key outside model-writable paths to enforce it.
A model that still has an unrestricted shell can bypass a Python wrapper.

## Evidence and exit

```bash
python3 harness/continuity.py --repo "$PWD" --db /trusted/runtime/baseline.db record \
  --session unique-runtime-session --phase OBSERVE --revision 0 --payload observation.json
```

The returned revision is required for the next record. Allowed phases are self-reported evidence;
recording EXECUTE does not execute commands. Canonicalization is deliberately outside this API.
EXIT requires every checkpoint/accounting field:
`objective`, `completed`, `unresolved`, `blockers`, `next_action`, `outputs`, `mutations`,
`receipts`, `retained_artifacts`, `unresolved_claims`.
An empty array explicitly records no items. EXIT atomically saves the checkpoint and closes the session.
Unknown execution prevents exit. Changed hydration sources require a new entry/session.

`export` validates the chain and emits JSON for review and admission through the existing Sentry policy.
Hashes detect accidental alterations; they are not signatures and cannot withstand an attacker who can
rewrite the entire DB. Back up the database with the SQLite backup API and persist exported evidence
and admitted checkpoints into Git through the operator's canonicalization path.
Multiple checkpoints are retained; latest per-work restoration is not automatic conflict reconciliation.

## Validation

```bash
python3 -m unittest discover -s harness -v
```

Tests cover missing entry/sources, path escape, stale hashes, identity reuse, work isolation,
checkpoint restoration, closed/expired sessions, revision conflict, integrity detection,
17 sessions, signed execution, invalid signatures, command mismatch, replay and unknown execution.

## Deployment gate

Not yet verified: S25/S26 runtime, service wiring, sole-executor restriction, trusted signer,
independent verifier/Sentry admission, automatic Git publication, remote freshness checks,
or hooks in existing paid-app conversations. Until those are installed, report HOST DEPLOYMENT PENDING.
