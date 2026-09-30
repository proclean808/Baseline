# Evidence Ledger v0.1

Status: CANONICAL CONTRACT CANDIDATE
Canonical clock: UTC, ISO-8601 with timezone.
Repository: proclean808/Baseline

## Rule

No consequential action becomes canonical merely because an agent says it happened.

Every run records:
- event_id
- timestamp_utc
- actor
- actor_type
- council_member
- session_id / run_id
- phase: ENTRY | DISCOVERY | PROPOSAL | AUTHORIZATION | EXECUTION | VERIFICATION | COMMIT | EXIT | FAILURE
- action
- target
- authority / authorization_receipt
- inputs_digest
- result: PASS | FAIL | BLOCKED | UNKNOWN
- evidence
- repo_commit_sha when applicable
- predecessor_event_id
- notes

## Council lifecycle

ENTRY -> HYDRATE -> DISCOVER -> PROPOSE -> AUTHORIZE -> EXECUTE -> VERIFY -> COMMIT -> EXIT

An ENTRY event declares identity, model/provider, retained state, tools/capabilities and work target.
An EXIT event declares mutations, artifacts, unresolved work, confidential material disposition, and final commit/receipt references.
A FAILURE/BLOCKED event is evidence and MUST NOT be silently converted into success.

## Storage

Human-auditable daily journal:
  evidence/ledger/YYYY/MM/YYYY-MM-DD.md

Machine-readable append stream:
  evidence/ledger/events/YYYY/MM/YYYY-MM-DD.jsonl

Receipts:
  evidence/receipts/<event_id>.json

Git commit SHA is part of evidence but does not replace runtime verification.
