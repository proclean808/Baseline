# DroidVNC / Portal / Council CLI discovery

Date: 2026-10-22. Device: Samsung S26 Ultra SM-S948U1. Evidence gathered via authorized Remote Desktop Commander Termux shell. This is a readiness inspection, not a completed remote-control or council setup.

## Verified installed packages
- net.christianbeier.droidvnc_ng (DroidVNC-NG)
- com.mobilerun.portal (Mobilerun Portal)
- ai.perplexity.app.android (Perplexity)
- com.termux and Termux:API
- Shizuku packages including moe.shizuku.privileged.api
- CLI: adb, python, node, ssh available on PATH

## Observed service state
- Mobilerun notification listener, accessibility service and keepalive service appeared in Android service dump.
- Enabled accessibility service list included Mobilerun, Automate, Voice Access, and others.
- DroidVNC service not seen in filtered service dump; not confirmed running.
- Port inspection using ss was denied by Android permissions, so no VNC listener confirmed.
- Android package enumeration emitted a work/secure profile user 150 SecurityException; do not bypass profile isolation.
- S25 inspection attempt was blocked by tool safety checks. No new S25 claims.

## Council approach
Observe each screen through authorized screenshot/UI hierarchy; read back composed text before send; verify model response; use CLI for controlled agent-to-agent message transport where owned services expose endpoints. Native ChatGPT/Gemini app sessions are not automatically local binary APIs. User requests take-one-tell-one council relay and Gemini-to-Perplexity handoff; not yet performed.

## Next acceptance gates
1. Open DroidVNC-NG on S26 and inspect permission and server state with user-visible confirmation.
2. Check whether it exposes a local VNC listener, with explicit user approval before enabling screen capture/control.
3. Compare with Mobilerun Portal and existing ADB screenshot approach.
4. Implement a bounded local CLI relay with identity, signed message receipt, and replay protection; benchmark observed latency.
5. Demonstrate a Gemini role handoff to Perplexity with visual verification.
