 # Continuity adapter test — 2026-12-07

Code commit f3d0942ce37f066955ca1636f0e873a38befd0c0. Local isolated Node v22.16.0 / Git 2.47.3 test, synthetic fixture only. Script SHA-256 4d1a7a26d66fa00847f2f8993afabb6f3638870b5efbae2d0ccf274d5af20d3b (local tested copy).

- PASS: 9 continuity checks (synthetic fixture; not an execution grant).
- PASS: committed scope instructions + handoff recovered.
- PASS: scope escape blocked.
- Known flaw: missing optional AGENTS files emit Git stderr diagnostics, despite successful recovery. Receipt hash is integrity-only, not proof of authenticity; full schema/chain validation and signed grant remain necessary. Tests did not execute the real canonical entry runtime.
- Beads not installed in isolated runtime; upstream GitHub DNS resolution failed. No live Claude hooks or Codex integration tested. Mobile checkouts unchanged.

Next action: obtain current PF1-Server execution grant and provision isolated canonical checkout, validate actual hydration receipt, pin and install Beads, wire hooks, perform fresh-session test on device. No canonical promotion or deployment claimed.
