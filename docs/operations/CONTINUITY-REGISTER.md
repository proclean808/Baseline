# PF1 continuity register — proposed 2026-12-07

Status: PROPOSED / noncanonical. Owner: Jonathan Behrendt. This document is a handoff, not an authorization grant or signed evidence receipt.

## Operating protocol

1. Rehydrate at duty entry from the current main branch, the prior day's subject-specific record, open register items, relevant contracts and evidence. Follow AGENTS.md and obtain ENTRY_READY when entering Council duty. Never claim hydration based on prose.
2. Each issue gets a stable ID, bucket, objective, current state, evidence references, blockers, dependencies, next executable step and acceptance criteria.
3. Discovery is not execution. After finding a candidate, perform the next authorized, low-risk verification step or record precisely why it cannot be performed. Do not close or silently abandon unresolved items.
4. Record each material attempt: timestamp, input, action, actual output, result, evidence location, and next action. Use dated handoff records (UTC timestamps); keep secrets out of Git.
5. At handoff, record exact branch/commit and unresolved state. Resume the same item next session; do not substitute a new research topic.
6. Council proposes; PF1-Server grants execution authority; adapters execute; verifier evaluates evidence. No canonical patch without current grant, passing verification and SignedReceipt. Draft branches are not canonical.
7. A blocked item remains open until its blocker is removed or the owner explicitly de-scopes it. No recurring or unattended execution is implied by this document.

## Open issue buckets — initial intake

| ID | Bucket | State | Next action |
|---|---|---|---|
| PF1-CONT-001 | Continuity / hydration | PROPOSED | Establish subject-specific handoff index, validate Council entry receipt and resume test |
| PF1-NET-001 | Teleport / VNet | DISCOVERED | Confirm actual version, licenses and Linux prerequisites; inventory PF1-Server runtime and choose a test TCP endpoint |
| PF1-MOB-001 | Android control | BLOCKED / unverified | Obtain authorized device adapter; perform pointer-only VNC test separately on S25 and S26 |
| PF1-REL-001 | Council relay | DISCOVERED | Inventory actual connected participants; test one round trip with correlation ID |
| PF1-LAB-001 | Teleport Labs / donor intake | DISCOVERED | Verify upstream repositories and licenses, record pinned commits before isolated evaluation |
| PF1-CELL-001 | Mobile connectivity | DISCOVERED | Confirm TextNow eSIM eligibility, permitted data and terms; test ordinary connectivity only if authorized |

### PF1-NET-001: first active technical workstream
Objective: Transparent authenticated TCP/SSH access from PF1-Server to authorized resources without replacing the independent execution-grant boundary.

References (candidate upstream sources; not proof of local deployment):
- https://goteleport.com/docs/connect-your-client/vnet/
- https://github.com/gravitational/teleport
- https://github.com/gravitational/teleport/blob/master/rfd/0163-vnet.md

Next steps:
- Record host OS, architecture, init system, resolver, existing Teleport client version, and whether an authorized test cluster exists. Do not expose credentials.
- Confirm current upstream support and license for exact version; choose native Linux control node before considering Android.
- After authorized setup, connect to a benign TCP test service by DNS, verify permitted access, verify denied access with an unprivileged test identity, and record disconnect/revocation behavior.
- Capture sanitized command output and audit event IDs. No production network change without an explicit grant.

Acceptance: reproducible allowed and denied connection tests plus audit evidence, documented host prerequisites and rollback procedure; independently evaluate evidence before VERIFIED. Android integration is a separate issue, not inferred.

### PF1-CONT-001: continuity acceptance
Start a fresh session, read current canonical register and prior subject handoff, obtain required entry receipt, reconstruct exact next step and execute one authorized test or record a precise blocker. Compare handoff state to observed state; demonstrate no dropped issues. Record resulting receipt and commit. No claim that native model memory becomes persistent.

### Remaining acceptance gates
- PF1-MOB-001: screen-recorded pointer movement on each authorized device; no other input; record device IDs and result without credentials.
- PF1-REL-001: sender/receiver identities, correlation ID, request/response evidence; no claims of all-member coverage from a single round trip.
- PF1-LAB-001: pinned upstream SHAs, source/license inventory and isolated reproducible smoke test.
- PF1-CELL-001: documented service eligibility, actual permitted connection test and plan restrictions; no assumption that free essential data supports agent traffic.

## Initial handoff

2026-12-07: User directed durable issue buckets, prior-day subject rehydration and incremental execution rather than stopping at discovery. Prior conversation contains candidate research and reported mobile-control blockers; it does not establish successful deployment. First technical item selected: PF1-NET-001. Host access, current signed grant and actual test endpoint have not been established in this chat. No deployment, clone, device action or network mutation claimed. This draft is for review and promotion under existing governance.
