# Two-phone bootstrap and collection order

Device roles: S26 Ultra is the operator; S25 Ultra is the keeper. Check each model on its own device with `getprop ro.product.model`.

1. Install the 0TapDance APK from `apps/droid-tap/` on both devices, enable NFC and use the same local Wi-Fi. Select **Keeper** on the S25 and **Operator** on the S26. Touch their backs and confirm the same pairing ID on both. A debug APK built successfully in GitHub Actions run `36341043518`; installation and the physical tap have not yet been verified.
2. Run `bash scripts/install-claude-termux.sh` in each phone's Termux. The script pins official `@anthropic-ai/claude-code@2.1.112` in a local directory, invokes it with Termux's Node binary, configures Desktop Commander with its direct Node entry point, checks MCP connectivity, then begins Claude account sign-in followed by GitHub sign-in and a Baseline checkout. A registered MCP entry alone is not a connectivity check.
3. Approve `claude auth login` on **each** device, then run `claude auth status --text` on each. Claude identity applies to Claude Code; it does not authorize ChatGPT or Google accounts.
4. The installer saves a Baseline context entry log after checkout. Open the Baseline checkout and run `node scripts/context-entry.mjs` when starting a later session. On the S26, run `bash scripts/phone-entry.sh s26`; on the S25, use `s25`. These read repo instructions and save a local phone snapshot. Grant Termux:API permissions if sensor readings are wanted.
5. Collection is nested and provenance preserving: (a) write a source inventory and time of capture, (b) retain each official provider export in private local storage, (c) normalize each supported export into private indices, (d) reconcile source hash and counts, and (e) only then synthesize or value ideas. For ChatGPT, use `python3 scripts/import_chatgpt_export.py /path/to/export.zip --output private/threadlocker/messages.jsonl`. The importer accepts a user-provided ZIP; it cannot fetch account history. Google Takeout and other providers need their own export and importer; Claude sign-in cannot supply those data.
6. Confirm a successful physical pairing, CLI version, account status, MCP Connected status, repo entry, and imported row counts independently on both phones. Do not mark a later stage done because an earlier stage passed.

## Observed on 2026-09-27

- S26 `SM-S948U1` connected through Desktop Commander. Official CLI `2.1.112` runs through `$HOME/.local/bin/claude`. An old `claude-code-termux@1.0.180` symlink in Termux's global `bin` caused the screenshot's missing package error; it was backed up as `claude.termux-edition` and the global launcher redirected to the pinned CLI. Plain `claude --version` and `proot -b $PREFIX/tmp:/tmp claude --version` both returned `2.1.112`. Desktop Commander `0.2.51` reported **Connected**. Android Downloads access and `~/Baseline` checkout were verified.
- `~/Baseline` cloned on the S26 from `codex/threadlocker-export-import`, with the Claude installer, context entry, and ChatGPT export importer present.
- S26 Claude OAuth was opened and is awaiting user approval; sign-in is not verified.
- Debug APK SHA-256: `40fbb4687600455624dc037797c64fa1b55ded68957390b15d6cce6124b6fb34`. Downloaded to S26 `~/Baseline/private/apk/app-debug.apk`; Android installer intent was sent, installation is unverified.
- S25 has not appeared in the connected device list. Its software and pairing state are unverified.
