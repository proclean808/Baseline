# Alpha Controller — Mobile-First Execution Contract

Status: SPECIFICATION ONLY; no live device acceptance yet.
Date: 2026-10-22

## User experience
Alpha (S26 Ultra) is the local controller; Beta (S25 Ultra) and Kappa (third Android) are independently authenticated remote sessions. Launcher shortcuts Beta and Kappa open live remote views, not simulated local home screens. No Alpha shortcut is necessary.

## Protocol gates
1. Discovery: identify device and capabilities without modifying it.
2. Authentication: user-approved pairing; no unauthenticated ADB exposure.
3. Streaming: show live remote screen and measured latency.
4. Input: explicit authorized taps, verified on target.
5. Routing: maintain separate session IDs and target selection.
6. Handoff: signed task envelope, acknowledgement, outcome receipt.
7. Recovery: timeout, revoke, disconnect, reconnect; fail closed.
8. Test: transition coverage, pairwise paths, reproducible randomized sequences.

## Security
Never expose an unencrypted ADB server to public networks. Separate watch approvals from autonomous model suggestions. Two independent cryptographic principals for high-risk authorization; no splitting plaintext passwords. No device-changing action without explicit user approval.

## Primary documentation
- https://github.com/Genymobile/scrcpy
- https://github.com/Genymobile/scrcpy/blob/master/doc/develop.md
- https://developer.android.com/media/grow/media-projection
- https://developer.android.com/reference/android/hardware/display/VirtualDisplay
- https://developer.samsung.com/
- https://termux.dev/docs
- https://tailscale.com/kb/

## Immediate acceptance test
Alpha opens Beta; live home screen visible; authorized tap produces verified effect on Beta; return to Alpha; open Kappa; disconnect Beta and verify Kappa unaffected; record latency, logs, timestamps, device identity, and recovery outcome.

## Pending
Verify S26 shell availability, installed remote-view client, S25 pairing, third device model, watch model and SIM eligibility. No installation, deployment, or live test is claimed.
