# PlatFormula.One / KORA information lattice
Captured 2026-11-14 22:31 PST. Status: LOCAL S25, not yet synced to GitHub/Keep/S26.
Source: live session plus S25 device observations. This is a recoverable index, not proof that every proposed component was deployed.

## Canonical buckets
00-inbox: unclassified incoming requests and captures.
01-inventory: device/app/package inventories and ownership.
02-poe: Poe bot discovery and CLAW Hub.
03-vercel: web deployment, homepage, Joyce.
04-grok: model/app bridge experiments.
05-nightcafe: creative tooling.
06-modules: reusable architecture and installer components.
07-harness: Android control, Shizuku, ADB, Termux:Boot.
08-evidence: logs, timestamps, acceptance tests, checksums.
09-vault-index: navigation, provenance, decisions, retrieval instructions.
10-recovery: boot, watchdog, crash and re-pairing runbooks.

## Retrieval
Termux: cd ~/ModSquad && cat 09-vault-index/INFORMATION-LATTICE.md
List: find ~/ModSquad -maxdepth 2 -type f | sort
Search: grep -Rni 'Termuku\|Shizuku\|Service Keeper' ~/ModSquad
Evidence: tail -n 20 ~/ModSquad/08-evidence/kora-health.csv
APK: ~/storage/downloads/Service-Keeper-v1.0.5-arm64.apk
GitHub repos are separate copies; this index is NOT a remote backup.

## State semantics
OBSERVED = read from device or direct tool response.
EXECUTED = command accepted, not necessarily successful.
VERIFIED = independently checked resulting state.
PROPOSED = design/research, not deployed.
BLOCKED = missing authorization, access, or failed validation.
Never upgrade state without evidence.

## Cross-links
07-harness/ANDROID-CONTROL-20261114.md
06-modules/TERMUKU-ZEROLINER-20261114.md
10-recovery/DUAL-PHONE-RECOVERY-20261114.md
08-evidence/kora-health.csv
~/.local/state/kora/boot.log
~/.local/state/desktop-commander/watchdog.log
