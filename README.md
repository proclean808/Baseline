# Dual phone recovery
Only S25 SM-S938U1 independently observed. S26 blocked: not connected to Desktop Commander or ADB.
Private inventory and credentials are excluded from Git.
Run source ./agent-env.sh to reuse a dedicated agent socket. Existing key is preserved.
SSH test server binds 127.0.0.1:18022, disables passwords and agent forwarding.
No LAN/public server or boot persistence is enabled until trusted transport is verified.
Run launch-session.sh claude or codex from a login shell after account status is verified.
Nix definition is a template, not an installed Nix-on-Droid environment.
Android reboot survival, MonkeySSH, cross-phone control and paid model sessions remain unverified.
Recovery: stop only the PID in ../private/sshd.pid; retain all pre-existing keys and services.

Joyce MVP: python joyce.py; open http://127.0.0.1:18080. Deterministic prototype; no paid model invoked. SQLite company profiles are private and excluded from Git. Investor answers use founder statements and explicitly mark absent evidence.
