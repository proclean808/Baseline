# Reactive Central Sentry

Reactive Central Sentry is BaseLine’s signal-correlation and admission-enforcement boundary.

It may:

- observe signed repository and runtime events;
- compute and attach dependency, freshness, and risk signals;
- open a governed decision request;
- quarantine or hold work under pre-existing fail-closed rules;
- route admitted proposals to Logic Lattice.

It may not:

- create or reinterpret policy;
- issue execution or commit grants;
- execute a mutation;
- verify its own work;
- apply a CanonicalPatch;
- edit evidence or receipts.

Logic Lattice is the policy-decision authority. Canonicalization additionally requires a current commit grant, passing independent verification, an exact base-state match, and a SignedReceipt.

`REACTIVE != SELF-AUTHORIZING`

`ADMISSION != MUTATION AUTHORITY`

`OBSERVED != VERIFIED != CANONICAL`
