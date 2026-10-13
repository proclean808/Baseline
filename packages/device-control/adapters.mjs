// Donor adapter declarations for device-control/v1.
//
// Each entry records what was found by SOURCE INSPECTION of the donor at a pinned
// commit (see knowledge/donors/android-control-2026-10-13.md for hashes and the
// capability mapping). `invoke` is intentionally a stub here: this module ships
// the declared capability surface and transport, not a live device binding. A
// real deployment supplies an `invoke` that performs the donor's transport and
// returns a device-control/v1 effect envelope. Until then every adapter reports
// status:"unknown" so nothing can mistake a declaration for a verified effect.

const stub = (adapter_id) => async ({ capability, request_id }) => ({
  status: 'unknown',
  outcome: 'unknown',
  error: `no live binding: ${adapter_id} declared but not wired to a device in this runtime`,
  request_id,
  capability,
  ms: 0,
});

// droidclaw / KiraService — companion Accessibility APK, HTTP on localhost:7070.
// Source: src/tools/kiraservice.js @ 5cc2bfd0 (22 endpoints). Richest UI surface.
export const kira = {
  adapter_id: 'kira',
  donor: 'levilyf/droidclaw @ 5cc2bfd02d5bfb7f70d0404a5afc40369ccda262',
  transport: 'http://localhost:7070 (Accessibility Service, no root)',
  supports: [
    'screen.read', 'screen.capture', 'ui.focused', 'apps.installed', 'apps.recent',
    'notifications.read', 'sensors.read', 'battery.read', 'clipboard.get',
    'ui.tap', 'ui.long_press', 'ui.swipe', 'ui.scroll', 'ui.type',
    'nav.back', 'nav.home', 'app.open', 'clipboard.set',
  ],
  probe: 'GET /health -> {"status":"ok"}',
  notes: [
    'FINDING(injection): call() builds the curl argument by interpolating ' +
    'JSON.stringify(body) inside single quotes (kiraservice.js L11-15); a value ' +
    "containing a single quote breaks out of the shell string. Any ui.type / " +
    'clipboard.set text is attacker-influencable. A real binding MUST pass the ' +
    'body via argv/stdin, not shell interpolation. Recorded, not exploited.',
    'FINDING(exposure): port 7070 is unauthenticated on loopback; any local app ' +
    'can drive the Accessibility service. Binding must add a local auth token.',
  ],
  invoke: stub('kira'),
};

// AndroidHarness — native app, path-routed shell across Shizuku / app-uid / toybox.
// Source: ShellTierRouter.kt + ShellPolicy.kt @ 3bb9d61a (v2.1, MIT). Shell donor.
export const androidHarness = {
  adapter_id: 'android-harness',
  donor: 'Sanuu7/AndroidHarness @ 3bb9d61a7e71cfbea988c294e067cf1da5056284 (v2.1)',
  transport: 'in-app ShellTierRouter (Shizuku shell-uid / app-uid Linux / toybox)',
  supports: ['shell.exec', 'screen.capture', 'ui.tap', 'ui.type', 'ui.swipe', 'ui.scroll', 'app.open'],
  probe: '/doctor self-test per tool family',
  notes: [
    'ShellPolicy.denyReason enforces a denylist + sandbox containment before exec ' +
    '(block-device writes always refused). Maps cleanly to the shell.exec HIGH floor.',
    'Browser/UI actuation is in-app WebView control, not system-wide UI injection.',
  ],
  invoke: stub('android-harness'),
};

// Mobile-Harness — native host + PRoot Ubuntu, C++ JNI "pipe multiplexer" spawn.
// Source: pocket_spawn.c + AgentDriver.kt @ 96b1da08 (v1.0.7, MIT). Exec/mux donor.
export const mobileHarness = {
  adapter_id: 'mobile-harness',
  donor: 'techjarves/Mobile-Harness @ 96b1da08d03af4f2d63970a3794c7fda068948c4 (v1.0.7)',
  transport: 'native fork/exec via pocket_spawn (pty or pipe), PRoot ARM64 userspace',
  supports: ['shell.exec'],
  probe: 'runtime bridge health + bounded exec echo',
  notes: [
    'pocket_spawn.c uses setsid + posix_openpt/pipe and SIGKILL on failure; a ' +
    'clean per-process boundary. README calls PRoot "not a virtualization boundary".',
    'Scope is shell/agent execution in a private rootfs, not Android UI control.',
  ],
  invoke: stub('mobile-harness'),
};

export const ADAPTERS = [kira, androidHarness, mobileHarness];
export default { kira, androidHarness, mobileHarness, ADAPTERS };
