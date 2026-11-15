# PlatFormula.One — Android Remote Control Recovery Library
Updated: 2026-11-15
Scope: Galaxy S25 Ultra and S26 Ultra. Source: 2026-11-15 conversation and its 18-entry Android Remote Recovery Dashboard.
Status: RESEARCH / DIAGNOSIS. No unattended-control solution has passed acceptance testing on both phones.

## Operational evidence (S25 only)
- Desktop Commander Remote 0.3.1 has repeatedly reconnected. At 14:06 PST two remote Node processes coexisted.
- Runit supervision intermittently reported "runsv not running"; bootstrap and service-daemon both have startup paths.
- Service Keeper com.shaunkleyn.service_keeper/.KeeperForegroundService was confirmed by Android dumpsys with isForeground=true, PID 17049 at inspection. This does not establish that it preserves Desktop Commander.
- Watchdog previously interpreted Shizuku probe failures as Service Keeper absence. A backup and Android-foreground-service-first check were applied on S25; a single check passed.
- Termux OpenSSH is installed; earlier SSH port 8022 address-in-use failures. Independent remote SSH reachability not verified.
- droidVNC-NG previously installed; persistent viewing/input not verified. S26 parity and sustained uptime unverified.

## Bucket A — Agent-native Android control
| Candidate | Purpose | Source | Gate |
|---|---|---|---|
| Claw Use Android | HTTP/CLI Android UI actions | https://clawhub.ai/4ier/skills/claw-use-android | Audit permissions, authentication, provenance; test |
| Android ADB ClawHub skill | ADB UI tree, tap, screenshots | https://clawhub.ai/staticai/skills/android-adb | Requires reliable ADB |
| Phone for AI Agent | Accessibility/WebSocket control | https://github.com/ponikar/phone-for-ai-agent | Experimental; audit and test |
| rish-mcp | Outbound Android shell MCP relay | https://github.com/turin-dev/rish-mcp | Preview; not production-verified |

## Bucket B — Shizuku community / privilege
| Candidate | Purpose | Source | Gate |
|---|---|---|---|
| Shizuku community catalog | Fork and compatibility index | https://github.com/rdevz-ph/awesome-shizuku-web | Validate Android 17 and maintenance |
| Shizuku apps catalog | Shizuku-compatible app discovery | https://github.com/MrHyperIon101/shizuku-apps | Validate each entry |
| Shizuku Next | Watchdog/startup fork | https://github.com/rdevz-ph/awesome-shizuku-web | Compare to installed stack before installing |
| ShizukuPlus | TCP/autostart API extension | https://github.com/rdevz-ph/awesome-shizuku-web | Present on S25; functionality unverified |
| shevery | Autostart/TCP/Dhizuku/terminal fork | https://github.com/rdevz-ph/awesome-shizuku-web | Compatibility/security review |
| aShell | Shizuku-backed shell | https://github.com/sunilpaulmathew/aShell | Requires privilege session |

## Bucket C — Screen / interactive desktop
| Candidate | Purpose | Source | Gate |
|---|---|---|---|
| droidVNC-NG | VNC server, accessibility input, repeater | https://github.com/bk138/droidVNC-NG | Previously installed; end-to-end test pending |
| RustDesk | Remote desktop and file transfer | https://f-droid.org/en/packages/com.carriez.flutter_hbb/ | Android unattended limitations |
| AVNC | Android VNC viewer for phone-to-phone tests | https://f-droid.org/en/categories/remote-access/ | Client only; needs VNC server |

## Bucket D — Independent shell / network
| Candidate | Purpose | Source | Gate |
|---|---|---|---|
| Termux OpenSSH | Shell/file access independent of Desktop Commander | https://wiki.termux.com/wiki/Remote_Access | Resolve port 8022 ownership, test off-device |
| SshDaemon / Sshd4a | Alternative SSH servers | https://f-droid.org/en/categories/remote-access/ | Evaluate package maintenance and security |

## Bucket E — Installers and catalogs
| Candidate | Purpose | Source | Gate |
|---|---|---|---|
| adv-install | Termux + Shizuku/rish APK installation | https://github.com/austinsager/adv-install | Installer only, not remote-control uptime |
| F-Droid remote access | Remote app discovery | https://f-droid.org/en/categories/remote-access/ | Catalog, not an execution channel |
| F-Droid droidVNC-NG | Package metadata/releases | https://cloudflare.f-droid.org/en/packages/net.christianbeier.droidvnc_ng/ | Confirm publisher/signature |

## Bucket F — Unverified leads / naming ambiguity
- GenSpark: AI agent/browser tooling; unattended Android device control **not established**.
- ADK installer: ambiguous name. Closest lead discussed was adv-install, not a confirmed identification.
- Desktop Commander Remote: vendor-dependent relay; retain as optional convenience only, not sole recovery path.
- Service Keeper: verified Android foreground service at one point; actual device survival and dependent-process retention remain unverified.

## Architecture and acceptance
1. COMMAND: independent SSH or secure outbound shell channel; remote access from a separate client required.
2. SCREEN: droidVNC-NG or RustDesk; verify screen capture and touch input.
3. PRIVILEGE: Shizuku/rish where authorized; distinguish privilege lifecycle from shell/network lifecycle.
4. SUPERVISION: one owner for each daemon; remove duplicate launch paths only after fallback verified.
5. EVIDENCE: timestamped process IDs, disconnect events, health and independent remote probes.
6. ACCEPTANCE: 60+ minutes stable, screen locked/backgrounded, network handoff, service termination/restart, device reboot, and S25/S26 separately. Do not mark SHIP before tests pass.

## Priority queue
P0: Inventory and reconcile all startup mechanisms (runit, Termux:Boot, watchdog, manual shells); avoid killing the only working channel.
P0: Establish independent authenticated SSH access; resolve port conflict.
P1: Test droidVNC-NG viewing/input independently.
P1: Audit ClawHub Claw Use Android and rish-mcp before granting control privileges.
P2: Evaluate F-Droid, Shizuku forks, RustDesk, AVNC, alternative SSH servers.
P2: Evaluate GenSpark and clarify ADK naming; no unsupported capability assumptions.

## Evidence discipline
Observed != verified unattended. Research candidate != installed. Installed != functioning. No secret, token, credential, or private device identifier should be committed.
