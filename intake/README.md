# Upstream intake queue

This directory holds machine-readable candidate manifests for routing upstream findings into siloed repositories. The manifest is an intake record, not installed code or permission to merge.

Workflow: SourceBot discovery → duplicate/license review → target adapter branch → contract tests → evidence ledger → signed authorization → protected PR.

No upstream code is imported automatically. Each candidate requires dependency inspection, license review, tests and explicit promotion authorization.
