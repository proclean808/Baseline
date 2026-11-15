// Capability probes. Each is a small POSIX sh script plus a parser that decides PASS/FAIL/BLOCKED.
// Capabilities are deliberately separate: a shell PASS says nothing about screen or input.
// Patterns use the [x]yz bracket trick so pgrep never matches the probe's own command line.

export const MARK = "__FE__";

/** Wrap a probe so output is framed and the probe's own exit code is captured. */
export function frame(id, body) {
  return `echo "${MARK}BEGIN ${id}"\n( ${body}\n) 2>&1\necho "${MARK}END ${id} rc=$?"\n`;
}

export function unframe(stdout, id) {
  const m = stdout.match(new RegExp(`${MARK}BEGIN ${id}\\n([\\s\\S]*?)${MARK}END ${id} rc=(\\d+)`));
  return m ? { out: m[1].trim(), rc: Number(m[2]) } : null;
}

const kv = (out) => Object.fromEntries(out.split("\n").map((l) => l.match(/^(\w+)=(.*)$/)).filter(Boolean).map((m) => [m[1], m[2]]));

export const PROBES = {
  identity: {
    gate: "A",
    describe: "device identity through the channel (model, Android release, boot id; serial hashed)",
    script: `echo model=$(getprop ro.product.model 2>/dev/null)
echo release=$(getprop ro.build.version.release 2>/dev/null)
echo sdk=$(getprop ro.build.version.sdk 2>/dev/null)
echo boot_id=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
echo serial_sha256=$( (getprop ro.serialno 2>/dev/null; getprop ro.boot.serialno 2>/dev/null) | head -1 | sha256sum 2>/dev/null | cut -c1-16)
echo uptime_s=$(cut -d. -f1 /proc/uptime 2>/dev/null)
echo termux=$([ -n "$PREFIX" ] && echo yes || echo no)`,
    parse(out) {
      const v = kv(out);
      if (!v.model || !v.boot_id) return { verdict: "FAIL", actual: v, detail: "no Android identity returned (is this an Android host?)" };
      return { verdict: "PASS", actual: v };
    },
  },
  shell: {
    gate: "A",
    describe: "authenticated command execution",
    script: `echo nonce=$FE_NONCE; id -u; echo ok`,
    parse(out, ctx) {
      return out.includes(`nonce=${ctx.nonce}`) && /\nok$/.test(out) ? { verdict: "PASS", actual: { echoed_nonce: true } } : { verdict: "FAIL", actual: out.slice(0, 300) };
    },
  },
  shared_files: {
    gate: "A",
    describe: "approved shared storage readable (Termux storage symlink)",
    script: `if [ -d "$HOME/storage/shared" ]; then echo shared=yes; ls "$HOME/storage/shared" | head -20 | wc -l | sed 's/^/entries=/'; else echo shared=no; fi`,
    parse(out) {
      const v = kv(out);
      if (v.shared !== "yes") return { verdict: "BLOCKED", actual: v, detail: "termux-setup-storage not granted on device" };
      return { verdict: "PASS", actual: v };
    },
  },
  packages: {
    gate: "D",
    describe: "package inventory via pm (count only; no app data)",
    script: `n=$(pm list packages 2>/dev/null | wc -l); echo packages=$n`,
    parse(out) {
      const n = Number(kv(out).packages);
      return n > 0 ? { verdict: "PASS", actual: { packages: n } } : { verdict: "FAIL", actual: out.slice(0, 200), detail: "pm unavailable from this context" };
    },
  },
  privilege: {
    gate: "D",
    describe: "Shizuku/rish privileged shell (uid 2000 expected)",
    script: `if command -v rish >/dev/null 2>&1; then echo rish=yes; echo uid=$(rish -c 'id -u' 2>&1 | tail -1); else echo rish=no; fi`,
    parse(out) {
      const v = kv(out);
      if (v.rish !== "yes") return { verdict: "BLOCKED", actual: v, detail: "rish not installed / not on PATH" };
      if (v.uid === "2000" || v.uid === "0") return { verdict: "PASS", actual: v };
      return { verdict: "BLOCKED", actual: v, detail: "rish present but Shizuku not running or not authorised (needs on-device start)" };
    },
  },
  screen_observe: {
    gate: "D",
    describe: "screen observation: privileged screencap returns a PNG (bytes discarded, never stored)",
    script: `if command -v rish >/dev/null 2>&1; then echo sig=$(rish -c 'screencap -p' 2>/dev/null | head -c 8 | od -An -tx1 | tr -d ' \\n'); else echo sig=none; fi`,
    parse(out) {
      const sig = kv(out).sig;
      if (sig === "89504e470d0a1a0a") return { verdict: "PASS", actual: { png_signature: true } };
      if (sig === "none" || !sig) return { verdict: "BLOCKED", actual: { sig }, detail: "no privileged screencap path (rish/Shizuku)" };
      return { verdict: "FAIL", actual: { sig }, detail: "screencap did not return PNG" };
    },
  },
  input: {
    gate: "D",
    requires: "allow_input",
    describe: "input injection: KEYCODE_UNKNOWN (0) via privileged input (no visible effect)",
    script: `if command -v rish >/dev/null 2>&1; then rish -c 'input keyevent 0' >/dev/null 2>&1; echo input_rc=$?; else echo input_rc=none; fi`,
    parse(out) {
      const rc = kv(out).input_rc;
      if (rc === "0") return { verdict: "PASS", actual: { input_rc: 0 } };
      if (rc === "none") return { verdict: "BLOCKED", actual: { input_rc: rc }, detail: "no privileged input path" };
      return { verdict: "FAIL", actual: { input_rc: rc } };
    },
  },
  phantom_killer: {
    gate: "C",
    describe: "Android child-process (phantom process) killer and Termux battery allow-list; these reset silently",
    script: `if command -v rish >/dev/null 2>&1; then
  echo monitor_phantom=$(rish -c 'settings get global settings_enable_monitor_phantom_procs' 2>/dev/null | tail -1)
  echo max_phantom=$(rish -c 'device_config get activity_manager max_phantom_processes' 2>/dev/null | tail -1)
  echo termux_doze_whitelisted=$(rish -c 'dumpsys deviceidle whitelist' 2>/dev/null | grep -c 'com.termux,')
  echo termux_standby_bucket=$(rish -c 'am get-standby-bucket com.termux' 2>/dev/null | tail -1)
else echo rish=no; fi
echo recent_sig9_hint=$(logcat -d -t 2000 2>/dev/null | grep -ci 'phantom' )`,
    parse(out) {
      const v = kv(out);
      if (v.rish === "no") return { verdict: "BLOCKED", actual: v, detail: "needs Shizuku/rish to read system settings; check Developer options manually" };
      const problems = [];
      const killerOff = v.monitor_phantom === "false" || Number(v.max_phantom) >= 1000;
      if (!killerOff) problems.push("phantom process killer ACTIVE (enable Developer options > Disable child process restrictions)");
      if (v.termux_doze_whitelisted !== "1") problems.push("Termux not on battery-optimisation allow-list (set battery: Unrestricted)");
      if (v.termux_standby_bucket && !/^(5|10|20)$/.test(v.termux_standby_bucket)) problems.push(`Termux standby bucket ${v.termux_standby_bucket} (restricted buckets get killed)`);
      return { verdict: problems.length ? "FAIL" : "PASS", actual: v, detail: problems.join("; ") || null };
    },
  },
  supervision: {
    gate: "E",
    describe: "runit supervision state and duplicate-process counts",
    script: `echo runsvdir_count=$(pgrep -x runsvdir 2>/dev/null | wc -l)
echo sshd_listener_count=$(pgrep -f '[s]shd -D' 2>/dev/null | wc -l)
echo dc_remote_count=$(pgrep -f '[d]esktop-commander.*remote' 2>/dev/null | wc -l)
if [ -n "$PREFIX" ] && [ -d "$PREFIX/var/service" ]; then
  for s in "$PREFIX"/var/service/*; do [ -d "$s" ] && echo "sv $(sv status "$s" 2>&1 | head -1)"; done
fi`,
    parse(out) {
      const v = kv(out);
      const services = out.split("\n").filter((l) => l.startsWith("sv ")).map((l) => parseSvStatus(l.slice(3))).filter(Boolean);
      const problems = [];
      if (Number(v.runsvdir_count) > 1) problems.push(`${v.runsvdir_count} runsvdir instances (expected 1)`);
      if (Number(v.runsvdir_count) === 0 && services.length) problems.push("service dirs exist but no runsvdir is running");
      if (Number(v.sshd_listener_count) > 1) problems.push(`${v.sshd_listener_count} sshd listeners (expected 1)`);
      if (Number(v.dc_remote_count) > 1) problems.push(`${v.dc_remote_count} Desktop Commander remote processes (expected <=1)`);
      for (const s of services) if (s.state !== "run") problems.push(`service ${s.name} is ${s.state}`);
      return { verdict: problems.length ? "FAIL" : "PASS", actual: { counts: { runsvdir: Number(v.runsvdir_count), sshd: Number(v.sshd_listener_count), dc_remote: Number(v.dc_remote_count) }, services }, detail: problems.join("; ") || null };
    },
  },
};

/** Parse one line of `sv status`, e.g. "run: /…/service/sshd: (pid 1234) 56s; run: log: (pid 99) 56s". */
export function parseSvStatus(line) {
  const m = line.match(/^(run|down|finish|fail|warning):\s*(?:[^:]*\/)?([\w.-]+):\s*(?:\(pid (\d+)\)\s*)?(\d+)?s?/);
  if (!m) return line.includes("unable to") || line.includes("fail") ? { name: line.split(":")[1]?.trim()?.split("/").pop() ?? "?", state: "fail", pid: null, uptime_s: null, raw: line } : null;
  return { name: m[2], state: m[1], pid: m[3] ? Number(m[3]) : null, uptime_s: m[4] ? Number(m[4]) : null };
}

export async function runProbe(transport, id, ctx = {}) {
  const probe = PROBES[id];
  if (!probe) throw new Error(`unknown probe ${id}`);
  if (probe.requires && !ctx[probe.requires]) return { probe: id, verdict: "BLOCKED", detail: `requires --${probe.requires.replace("_", "-")}` };
  if (transport.manual) return { probe: id, verdict: "BLOCKED", detail: "manual channel: run this probe through a drivable transport" };
  const nonce = ctx.nonce ?? Math.random().toString(36).slice(2);
  const res = await transport.exec(`FE_NONCE=${nonce}\nexport FE_NONCE\n${frame(id, probe.script)}`);
  const framed = unframe(res.stdout, id);
  if (res.exit_code !== 0 && !framed) {
    return { probe: id, verdict: "FAIL", exit_code: res.exit_code, ms: res.ms, detail: `transport failed: ${res.stderr.trim().slice(-300)}` };
  }
  if (!framed) return { probe: id, verdict: "FAIL", exit_code: res.exit_code, ms: res.ms, detail: "probe output not framed (shell mismatch?)" };
  const parsed = probe.parse(framed.out, { nonce });
  return { probe: id, ...parsed, exit_code: framed.rc, ms: res.ms };
}
