# Research Gate: Primary-Source, Full-Path, Fail-Closed

Effective: 2026-10-15 America/Los_Angeles

This gate applies before architecture selection, donor adoption, vendor recommendation, dependency installation, account signup, purchase, or implementation based on external claims.

## Required sequence

1. Define the exact decision and acceptance criteria.
2. Search broadly enough to identify the credible candidate set.
3. Open every candidate page used as evidence. Search-result snippets are discovery only.
4. Follow redirects and required documentation links until the actual implementation, price, license, dependency, account requirement, and operational boundary are known.
5. Prefer first-party product pages, official documentation, source repositories, licenses, release notes, and regulatory filings. Use community reports for failure modes and workarounds, not as sole proof of product capability.
6. Record retrieval accounting for each candidate: discovered, opened, fully inspected sections, used, discarded, and discard reason.
7. Verify:
   - owner and canonical repository;
   - license and branding restrictions;
   - active maintenance and latest meaningful release;
   - install/runtime dependencies;
   - hidden paid services, API charges, hosted dependencies, redirects, and lock-in;
   - data path, credential path, retention, and exportability;
   - Android/Termux compatibility when relevant;
   - whether the claimed capability exists now rather than on a roadmap.
8. Reproduce the smallest relevant operation before adoption.
9. Compare at least three credible candidates when three exist.
10. Stop implementation immediately if evidence invalidates the selected path.

## Mandatory contradiction stop

When research shows the active plan is wrong, incomplete, more expensive, less open, or dependent on an unwanted intermediary:

- mark the plan BLOCKED;
- state the contradiction and its source;
- preserve completed work without merging or deploying it;
- present the corrected path, tradeoff, and migration cost;
- resume only on the corrected path when it remains inside the authorized scope.

Do not continue merely to preserve sunk work.

## Evidence grades

- A: primary source plus reproduced operation.
- B: primary source corroborated by independent evidence.
- C: credible secondary evidence only.
- D: search snippet, marketing assertion, roadmap, or unverified community claim.

Only grade A or B may authorize implementation. Grade C may justify further investigation. Grade D may not drive a build or purchase.

## Dead-end rejection

Reject a candidate when its practical path is primarily:

- another paid middleman without unique value;
- a redirect to an IDE, hosted wrapper, reseller, or token broker;
- unavailable source presented as open source;
- a dormant or abandoned repository;
- incompatible with the target runtime;
- dependent on credential extraction, policy evasion, or non-exportable lock-in.

## Reporting contract

Every research-backed implementation report must include:

- decision;
- evidence grade;
- pages opened;
- redirect/dependency chain;
- candidates discarded and why;
- test performed;
- SHIP, BLOCKED, or FAIL status;
- unresolved claims.

A statement that pages were reviewed means the relevant primary pages and necessary linked documents were actually opened. Anything less must be labeled preliminary.
