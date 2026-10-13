# S26 assistant entry point

Run the scoped installer from this checkout:

```bash
bash scripts/install-agentctl-termux.sh
```

It reuses the qualified existing OpenCode `1.18.23` launcher/backend, existing Claude installation, sessions and Termux API commands. It corrects OpenCode's temporary directory to Termux's writable `$PREFIX/tmp`; an unset temporary directory was producing `EACCES` at `/tmp/opencode` on this S26. It installs `~/.local/bin/agentctl` and a private Python controller, preserving changed pre-existing controller files in private backups. It performs no package upgrade, Node replacement, assistant login, credential migration, inference call, microphone prompt or TTS playback.

This target is `SM-S948U1`, aarch64, SDK 36. The existing OpenCode launcher is an Android ELF forwarding through an already installed **glibc compatibility layer** to a GNU/Linux binary. This is not evidence of an Android-native OpenCode backend. `apt-cache policy/show opencode` supplied no official repository candidate on October 13, 2026. Do not reinstall or downgrade working Node `26.4.0` to `nodejs-lts`.

Qualified existing runtime:

| Component | SHA-256 |
|---|---|
| `$PREFIX/bin/opencode` | `98a1209a9a2acefe9d3edf3b165022dbe5b094ce4777fa6594a02a2e3655319b` |
| `~/.local/share/opencode-termux/bin/opencode` | `ef8514274321679d97f1c7f2ad251890d7f073f2fca743859f379bff55085ac8` |

The controller refuses a changed OpenCode pin instead of silently substituting another build. Ordinary agent commands retain their usual authorization and permission behavior.

```bash
~/.local/bin/agentctl doctor
~/.local/bin/agentctl claude
~/.local/bin/agentctl opencode
~/.local/bin/agentctl context
~/.local/bin/agentctl voice
~/.local/bin/agentctl stt
~/.local/bin/agentctl tts /absolute/path/to/private/transcript.txt
```

STT invokes `termux-speech-to-text` explicitly and saves its **plain-text stdout**, not a JSON string, in private mode-0600 files under `~/.local/share/statestack/voice`. Its normal output is already the final recognition line; the adapter selects the last nonempty line defensively. It prints only the filename, character count and hash. It does not send the recording/transcript to any model or execute it. Android may still require the user to approve microphone/speech-recognition access; a timeout or empty transcript remains a failure. Android's recognition service determines whether recognition uses a network.

TTS reads a supplied owned mode-0600 text file and passes its bytes on stdin to `termux-tts-speak`; it does not interpolate speech text into a shell command. A completed CLI call is recorded as such; it does not prove the user heard audio.

`voice` completes one explicit speech-recognition → existing Claude account → TTS turn. Android microphone/recognition prompts remain normal; there is no continuous listener or wake word. The transcript goes to Claude on stdin, with built-in tools disabled, strict empty MCP configuration, no user/project/local settings sources, JSON output and `dontAsk` permission mode. This mode denies actions that would prompt instead of eliciting a planning workflow. Appended system instructions request a concise final answer in plain spoken text without simulated execution. API-key/provider environment overrides are removed so the CLI uses its existing account login; no new login or credential copy is performed. The Claude invocation receives no shell or phone-control tools.

Claude stdout is read incrementally with a hard 128 KiB cap and 90-second deadline. Only a successful JSON result with `is_error: false` and a nonempty answer of at most 8,000 characters reaches TTS. The adapter rejects tool-call markup, including `function_calls`, `invoke`, tool-use tags and HTML-escaped variants, before writing an answer file. Fenced code also fails closed. The explicit TTS path applies the same validation to existing private text files. Raw CLI stdout/stderr, transcript and answer stay in private files. The displayed and saved receipt contains timestamps, stage statuses, paths and hashes; failed speech, CLI, JSON validation or TTS stops the turn and records the failed stage. `tts_command_completed` means the TTS command completed, with `audibility_verified: false` until target-device confirmation.

## Qualified upstream candidates

- [guysoft/opencode-termux](https://github.com/guysoft/opencode-termux), MIT: GitHub API `releases/latest` returned stable release `v0.2.1`, app `1.17.9`, on October 13. Its current README also mentions a separate `opencode2` prerelease; repository release tags and app versions differ. The previously proposed generic `latest/download/opencode-aarch64.*` URLs do not match the observed stable asset names. No fallback installation was performed.
- Exact stable ZIP: `https://github.com/guysoft/opencode-termux/releases/download/v0.2.1/opencode-1.17.9-android-aarch64.zip`, SHA-256 `0c77d4b8f286e01ba08c9e9aeca8c73a0e0c655342044ab3a59cf1953093a9b0`.
- Exact deb: `https://github.com/guysoft/opencode-termux/releases/download/v0.2.1/opencode_1.17.9_aarch64.deb`, SHA-256 `8d5dec3eca5e087df6fddc30d86dda58be4029b866d55e71bb10eb209d5eb6f5`.
- [PokeClaw](https://github.com/agents-io/PokeClaw), Apache-2.0: interpreting “Poki/PokiClaw” as PokeClaw is an inference. Qualified public release `v0.7.1`, package `io.agents.pokeclaw`, minimum SDK 28, target SDK 36. The README requires arm64 and 8 GB RAM, recommends 12 GB+, and identifies a ~2.6 GB first local-model download. S26 meets the stated OS/architecture/RAM requirements; actual GPU/model/automation behavior remains untested.
- Exact APK: `https://github.com/agents-io/PokeClaw/releases/download/v0.7.1/PokeClaw_v0.7.1_20260526_184329.apk`, SHA-256 `6c3e3179b53ef8533ed3af1cfb3eb5a0801abd53b2d86aec5e45b6180b686e0d`. Downloading the APK does not install it, launch it, grant Accessibility, or download its models.

Primary source checks: OpenCode `v1.18.23` import/export commands and global/flag modules; Termux API speech/TTS scripts; PokeClaw `v0.7.1` README and `app/build.gradle.kts`; GitHub release metadata for the two donor repositories.

## Validation

OpenCode `--version`, import/export help and an isolated synthetic import/export fixture passed on S26. The fixture used fresh XDG directories, pure mode, disabled model-catalog fetching and disabled auto-update, and preserved one synthetic session/message/text part. No real user conversation or credentials were used, and no inference was requested.

```bash
bash -n scripts/install-agentctl-termux.sh
python3 -m unittest discover -s tests -p test_agentctl.py -v
```

Voice adapter tests mock Android services and cover plain-text handling, private files, timeouts, permissions, symlink refusal and text delivery over stdin. Live microphone permission and audio playback are separate target-device checks.
