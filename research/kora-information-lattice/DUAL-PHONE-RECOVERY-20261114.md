# Dual phone recovery: verified vs pending
Captured 2026-11-14 22:31 PST.

S25 VERIFIED:
- Boot script ~/.termux/boot/00-kora-bootstrap automatically ran after reboot.
- dc-watchdog and kora-health started; remote Desktop Commander reconnected.
- Service Keeper 1.0.5 package installed.
S25 OPEN:
- ADB wireless transport missing post-reboot.
- Duplicate Desktop Commander remote agents when manually launched.
- Service Keeper authorization/monitor rules not verified.
- Shizuku/rish privilege path not verified.
S26 BLOCKED:
- No connected Desktop Commander endpoint; package and boot parity not verified.

Recovery evidence:
~/.local/state/kora/boot.log
~/.local/state/desktop-commander/watchdog.log
~/ModSquad/08-evidence/kora-health.csv
~/ModSquad/08-evidence/kora-alerts.log
~/ModSquad/08-evidence/s25-reboot-test-start.txt
~/ModSquad/08-evidence/s25-reboot-command.log

Do not confuse Android wireless ADB, Shizuku server and Desktop Commander Node remote session; independent lifecycles.
Do not reboot the only reachable phone without explicit authorization and recovery plan.
