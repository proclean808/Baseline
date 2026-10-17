# Evidence State

Deterministic, dependency-free reducer for evidence-bounded state proposals.

It intentionally does **not** write canonical state. Every result carries `canonical: false` and
must pass Logic Lattice authorization plus Reactive Sentry admission before canonical mutation.

Reference provenance is documented in `protocols/EVIDENCE_BOUNDED_STATE.md`.
