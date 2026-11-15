# device-harness: two-phone control-plane acceptance (issue #18)

This is an independent controller and acceptance harness for the S25 / S26 Termux control plane. It answers one question with receipts instead of guesses: **can each phone be reached, restarted and recovered without losing the only way in?**

Status of this code: built and tested **without a phone**.
- 28 deterministic tests run against a simulated runit device.
- One end-to-end test runs over a real OpenSSH server.
- No on-device receipt exists yet, so every gate reads `NOT RUN` until it is executed on the phones.

## Why connectivity keeps dropping (what the harness checks)

1. **Android's child-process ("phantom process") killer.** It kills app child processes past about 32, or under high CPU. Everything in Termux counts: Desktop Commander, node, sshd, runsv and the watchdogs. The setting that disables it can be reset by updates. Probe: `phantom_killer`.
2. **Competing restarters.** Several launch paths start the same daemon (runit, Termux:Boot, `pf-recover-remote`, a keeper, a cron line). Each restart adds processes, which feeds item 1, and the second copy fails to bind its port. Checked by `doctor` and gate E.
3. **One channel.** If the only way in is the process being restarted, a restart is a lockout. Gate B refuses to restart through a channel that depends on the service.

## Layout

```
bin/fe-dev.mjs          controller CLI (Node >= 20, no dependencies)
lib/transport.mjs       ssh (key-only, pinned host keys, no forwarding) | local | fake | manual
lib/probes.mjs          capability probes: identity, shell, shared_files, packages, privilege,
                        screen_observe, input, phantom_killer, supervision
lib/scenarios.mjs       verify, restart, crashtest, soak, reboot, cross, doctor
lib/doctor.mjs          read-only inventory parser + lifecycle-conflict diagnosis
lib/evidence.mjs        redacted, hash-chained JSONL ledger (REQUESTED/EXECUTED/VERIFIED/FAILED/BLOCKED)
lib/report.mjs          per-device dashboard + gate matrix (SHIP / PARTIAL / BLOCKED)
device/inventory.sh     on-device, read-only
device/bootstrap.sh     on-device, dry-run by default; --apply backs up first
device/rollback.sh      restores the bootstrap backup (dry-run unless --apply)
devices.example.json    controller config template (no secrets)
```

## Runbook

### 0. On each phone, done by hand

These steps can't be done remotely. Each needs one tap or one setting:
1. **Developer options → "Disable child process restrictions"** (Samsung: search settings for "child process"). Reboot.
2. Settings → Apps → Termux (and Shizuku, Tailscale, droidVNC-NG) → Battery → **Unrestricted**. Remove them from *Sleeping apps* and *Deep sleeping apps*.
3. In Termux, pull down the notification and tap **Acquire wakelock**.
4. Install the **Tailscale** app and sign in. Approve the VPN prompt. Note the device's tailnet name.
5. If you want the UI and privilege gates: start **Shizuku** and authorise Termux (`rish`).

### 1. On each phone: bootstrap (single sshd owner)

```sh
# copy device/ to the phone (git clone Baseline, or termux-setup-storage + copy)
sh device-harness/device/bootstrap.sh            # read the plan
# add ONE public key per agent BEFORE --apply (key-only auth is skipped otherwise, to avoid lockout):
echo 'no-port-forwarding,no-agent-forwarding,no-X11-forwarding ssh-ed25519 AAAA... fe-claude-s25' >> ~/.ssh/authorized_keys
sh device-harness/device/bootstrap.sh --apply    # backs up, installs openssh+termux-services, enables runit sshd
```

The bootstrap does **not** stop Desktop Commander or remove other launchers. It lists them as `duplicate-launch-candidate` lines.

### 2. On a controller (laptop, or the *other* phone)

```sh
ssh-keygen -t ed25519 -f ~/.ssh/fe_claude_s25 -N ''        # one key per agent per device
cp device-harness/devices.example.json ~/.config/fe-dev/devices.json   # fill in tailnet names
ssh-keyscan -p 8022 s25.<tailnet>.ts.net >> ~/.config/fe-dev/known_hosts  # then verify the fingerprint on the phone
node device-harness/bin/fe-dev.mjs verify s25 --agent claude
node device-harness/bin/fe-dev.mjs doctor s25
```

### 3. The acceptance scenarios (issue #18)

| # | Scenario | Command | Gate |
|---|---|---|---|
| 1 | S25 external command | `fe-dev verify s25` (from a host that is not S25) | A |
| 2 | S26 external command | `fe-dev verify s26` | A |
| 3 | S25→S26, S26→S25 | `fe-dev cross s25 s26`, `fe-dev cross s26 s25` (needs `peers` keys) | cross |
| 4 | Screen, then input, separately | `fe-dev verify s25 --probes screen_observe`, then `--probes input --allow-input` | D |
| 5 | Restart only with a verified second channel | `fe-dev restart s25 sshd --pattern '[s]shd -D'` | B |
| 6 | Locked, 60-minute independent probes | lock the phone, then `fe-dev soak s25 --minutes 60 --interval 60` | C |
| 7 | Network drop / handoff | during the soak, toggle Wi-Fi off, wait 2 min, back on; airplane mode 1 min | C |
| 8 | Reboot and recovery | `fe-dev reboot s25`, then reboot the phone and leave it locked | C-reboot |
| 9 | Deliberate daemon failure | `fe-dev crashtest s25 sshd --yes --pattern '[s]shd -D'` | E |
| 10 | Audit | `fe-dev ledger-verify && fe-dev report --out report.md` | F |

Exit codes: `0` PASS, `1` FAIL, `3` BLOCKED. `--json` gives machine output for ChatGPT, Claude Code or other builder agents. Each agent uses its own key (`--agent <name>` is recorded in every receipt).

**Gate B needs a channel that doesn't depend on sshd.** Desktop Commander is a vendor relay the harness can't drive, so it can't serve as the verified secondary channel. The recommended pattern is a separate rescue SSH server (Termux `dropbear` on port 8023, its own runit service). Each daemon then has exactly one supervisor, and each can restart the other. Until a second drivable channel exists, `restart sshd` correctly reports **BLOCKED**.

### 4. Removing duplicate launchers (only after evidence)

```sh
sh device/bootstrap.sh --apply --disable-duplicates ~/.local/state/fe-dev/ledger.jsonl
```

This refuses unless the ledger holds a `VERIFIED` secondary-channel receipt from the last 60 minutes. It only comments lines out, with a timestamped backup of each file.

### Rollback

```sh
sh device/rollback.sh            # shows what the last backup contains
sh device/rollback.sh --apply    # restores it
```

## Evidence rules

- Every action writes `REQUESTED`, then `EXECUTED`, then `VERIFIED` / `FAILED` / `BLOCKED`, with timestamp, controller host, agent, harness commit, device, transport, expected and actual.
- Receipts are SHA-256 hash-chained (`fe-dev ledger-verify`). They are not signatures.
- Redaction before write covers GitHub, API, Slack and AWS tokens, bearer headers, `key=value` secrets, private keys, IPs and tailnet addresses, the Termux home path and app-private paths.
- Probes never read protected app data. `screen_observe` checks only the PNG signature and discards the bytes.
- A shell PASS is never reported as full phone control. UI gates are separate and stay `BLOCKED` without an authorised privileged path.

## What this does not do (yet)

- **Issue item 7** (app, provider and credit inventory and the scheduler) is a separate workstream and is not in this harness.
- **No vendor-relay automation.** Desktop Commander stays a manual or optional channel.
- **No external alerting.** The soak detects outages, but nothing pages you. Run `fe-dev soak` from a host other than the phone (a laptop, or cron on the other phone) to get an external watchdog.
