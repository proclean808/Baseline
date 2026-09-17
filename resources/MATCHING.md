# Donor Symmetry + Sift Contract

## Symmetry scan

A donor/project comparison produces a score vector, never an adoption decision.

- functional_fit: same user-visible or machine capability
- architectural_fit: compatible boundaries/contracts
- local_first_fit: can operate without mandatory metered inference/service
- deterministic_fit: exposes testable/structured interfaces
- license_fit: compatible reuse terms
- maintenance: freshness, releases, issue health
- evidence: quality of docs/tests/provenance
- novelty: adds capability not already present

`MATCHED` means only that the comparison ran and evidence was stored.

## Sift

Sift is the reprioritization layer. It may raise review priority from observable signals such as repository releases/commits, funding/launch activity, product updates, citations/news, security advisories, or adoption signals. Sift does not alter authority or donor status.

Suggested review priority:

`priority = match_fit * freshness * signal_strength * evidence_confidence`

All factors must retain their raw evidence so the aggregate can be recomputed.

## Admission

Only an explicit qualification/admission step may move a record to `QUALIFIED` or `ADMITTED`. License/security review and target-specific verification are mandatory before code reuse.
