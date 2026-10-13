# Android device-control donor audit — 2026-10-13

Scope: source-level audit of the Android device-control donors that appear in this
repository's own records (`docs/work-resume.md` supplied AndroidHarness and
Mobile-Harness; droidclaw/Kira is recorded in operator chat history). This is the
**first** of the requested 12-donor pass. The remaining donor names are held in a
ChatGPT-hosted page (`aphoric-collage.proclean808.chatgpt.site`) that returned
HTTP 401 to this runtime; they are NOT guessed here. When that list is supplied,
each name reconciles against the contract in `packages/device-control/`.

No APK was installed. No phone was connected (both remote agents Offline per
`docs/work-resume.md`). No donor was executed except droidclaw's pure-JS modules
run in-process for the conformance fake. Findings are OBSERVED from source unless
marked otherwise.

## Pinned sources

| Donor | Commit | License | Version |
|---|---|---|---|
| Sanuu7/AndroidHarness | `3bb9d61a7e71cfbea988c294e067cf1da5056284` | MIT | 2.1 (versionCode 25, minSdk 26, targetSdk 36) |
| techjarves/Mobile-Harness | `96b1da08d03af4f2d63970a3794c7fda068948c4` | MIT | 1.0.7 (versionCode 8, minSdk 28, targetSdk 36/28) |
| levilyf/droidclaw (Kira) | `5cc2bfd02d5bfb7f70d0404a5afc40369ccda262` | MIT | pkg 0.1.0 |

File SHA-256 (inspected files):

| File | SHA-256 |
|---|---|
| AndroidHarness ShellTierRouter.kt | `27ef1fcfaff5586293c73be0e948813abbd5fe9e89336e73035a7dddb2549dd1` |
| AndroidHarness ShellPolicy.kt | `b4ffca75ec3cf517e5c9af55075c0c23fd8e473fbd0a4559b4ab9cb0670ba280` |
| Mobile-Harness pocket_spawn.c | `f694fe9c8ed88a78bc323e010043c0c72aab3f28cd0ee156cc87fe523dacee81` |
| Mobile-Harness AgentDriver.kt | `a76244824bb8b24d2f327f6b5c761493e36bf106eff88f1ff0b6159146d1c11b` |
| droidclaw kiraservice.js | `200f2553b3ee042fe5cbcbde1e6a6bb8f0181204b5b5cdbad8513ffc0ce4e03e` |
| droidclaw exec.js | `820d08d77b97eecd2778d6aa086d36c1aa588f076ab872e41bec4b74d1c9d3ee` |

Mobile-Harness submodules (declared, not fetched): `third_party/proot` →
termux/proot; `third_party/libandroid-shmem` → termux/libandroid-shmem.

## Capability decomposition

- **droidclaw / Kira** — widest UI surface. Companion Accessibility APK, HTTP on
  `localhost:7070`, no root. 22 endpoints: screenshot, find_and_tap, tap,
  long_press, swipe, scroll, get_focused, back, home, open, installed_apps,
  recent_apps, type, clipboard get/set, notifications, volume, brightness, torch,
  wake, lock, sensors, record_audio, wifi_scan, battery. Maps to the full
  observe + UI-actuate set of the contract.
- **AndroidHarness** — shell donor. `ShellTierRouter` routes each command by path
  region to Shizuku shell-uid / app-uid Linux toolchain / toybox fallback;
  `ShellPolicy.denyReason` applies a denylist + sandbox containment before exec.
  Also in-app (WebView) browser actuation — not system-wide UI injection.
  Shizuku 13.1.5, okhttp 4.12.0.
- **Mobile-Harness** — exec/mux donor. Native C++ `pocket_spawn` (fork + setsid +
  posix_openpt/pipe, SIGKILL on failure) under a PRoot ARM64 Ubuntu userspace,
  driven through a JNI "pipe multiplexer". `AgentDriver` is a clean capability
  enum (API_KEY, ACCOUNT_LOGIN, …, INTERACTIVE_APPROVALS). Scope is agent/shell
  execution in a private rootfs; no Android UI control.

## Findings

- **FINDING (injection), droidclaw kiraservice.js L11-15 — OBSERVED from source,
  NOT exploited.** `call()` builds the `curl` argument string by interpolating
  `JSON.stringify(body)` inside single quotes. A body value containing a single
  quote escapes the shell string. `type_text` and `clipboard_set` carry
  externally-influencable text straight into this path. A device-control/v1
  binding for Kira MUST pass bodies via argv/stdin, never shell interpolation.
  (A proof-of-concept was deliberately not built.)
- **FINDING (exposure), droidclaw — OBSERVED.** Port 7070 is unauthenticated on
  loopback; any local app can drive the Accessibility service. The binding must
  add a local auth token before this adapter leaves LOW trust.
- **AndroidHarness** block-device writes are always refused by `ShellPolicy`;
  this aligns with the contract's `shell.exec` HIGH floor.
- **Mobile-Harness** README states PRoot is "not a virtualization boundary or
  hardened security jail" — treat guest execution as inside the app trust
  boundary, consistent with the contract's TRANSPORT != VERIFIED invariant.

## Adapter contract produced

`packages/device-control/` — `contract.json` (device-control/v1), `index.mjs`
(validation, band resolution, `proposeEffect` which never self-authorizes),
`adapters.mjs` (the three donor declarations above, each with a non-binding
stub `invoke` reporting `status:"unknown"`). Tests: `tests/device-control.test.mjs`
(9 cases). Every capability carries a Logic Lattice band; `shell.exec` and
`ui.type` are pinned to a HIGH mandatory floor no score can lower.

## Gates still open

- Real donor names list (12) — blocked on the 401 ChatGPT page.
- Live `invoke` bindings — blocked: no connected device; adapters ship as
  declarations only.
- On-device verification of any effect — NOT RUN.

## Addendum — autodroid wired as a proposer, + Vosk STT (2026-10-13)

- **autodroid** (`proclean808/autodroid` @ `f9fbd6b37ac3692b2c2243e36392e4bcee657083`).
  `bin/worker.py` (sha256 `7ec12a71b2078fd56f1038cb178810a72242e3687f5259d32d2994dc9e013a92`)
  is a PLANNER seat: reads a goal, calls local Ollama, writes an
  `autodroid.receipt.v1` with `policy {allow_shell:false, allow_network:false,
  side_effects:"none"}`. It performs no device actuation. `policy.json` blocks
  banking/authenticator/wallet apps and requires confirm for send_message /
  purchase / external_write. Receipts are content-hashed (`receipt_sha256` over a
  canonical JSON form). Path B (`crossrepo.py`) is a Git superproject/submodule
  control plane, out of scope for device control.
  WIRING: because autodroid actuates nothing, it is NOT a device-control adapter.
  It is wired as a PROPOSER via `packages/device-control/planner.mjs`: a
  `planned` receipt's steps become device-control proposals (`authorized:false`),
  each carrying its Logic Lattice band; non-action steps are surfaced as
  `unmapped`, never guessed into an actuation; `rejected`/`needs_clarification`
  receipts forward nothing.
- **Vosk** (`alphacep/vosk-api`, Apache-2.0) added as the first `voice-control/v1`
  STT adapter (`packages/voice-control/`). Offline, Kaldi-based, Termux-capable;
  the engine Dicio uses. Declared only (stub transcribe, status=unknown → not
  forwardable). Fail-closed floor 0.6: a transcript below the floor, empty, or of
  unknown confidence is never forwarded to intent.
