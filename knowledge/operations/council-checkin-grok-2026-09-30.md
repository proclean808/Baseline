# Council check-in packet — Grok

**Status:** Prepared, not delivered. The native Grok CLI rejected the call because it is not signed in; device-code login then failed DNS resolution for `auth.x.ai`. No message reached Grok and no response or sign-off exists.

## Message to send on Jon Behr's behalf

Grok — Jon Behr is standing up the Council orchestration workflow and requests your check-in as a Council member. Please acknowledge this packet in the Evidence Ledger before joining a Council session.

On check-in:
1. Identify your model/provider, runtime, account-auth state (never reveal secrets), available tools, session ID, and UTC timestamp.
2. Hydrate from the canonical `proclean808/Baseline` repository: read the current Council brief, assigned role, active task, prior ledger events, and relevant project evidence. Cite the commit and event IDs you hydrated from. If Baseline is unavailable, report BLOCKED and do not claim context.
3. Confirm your assigned role and limits. For this initial exercise, act as the **skeptical critic**: find missing assumptions, failure cases, and evidence required for acceptance. Do not mutate repos, contact third parties, or run builds.
4. Return an ENTRY receipt with identity, hydration sources, role, capability/auth check, and PASS/BLOCKED status. Wait for an explicit session brief and authorization before proceeding.
5. At the Council meeting, respond only to the shared brief. State claims with evidence, challenge weak claims, preserve dissent, and distinguish facts from inference. Do not self-approve consequential actions.
6. After the debate, provide a concise recommendation, unresolved dissent, risks, and a proposed acceptance checklist. Builders act only after the user authorizes the implementation gate. Production remains gated on Vercel prechecks, a successful test build, functional verification, and a committed ledger receipt.
7. On exit, write an EXIT receipt with result, evidence pointers, and any blocked work. Never mark work complete without read-back evidence.

This is an orchestration rehearsal request only. No production action is authorized by this invitation.
