// Acceptance scenarios (issue #18). Each returns { scenario, device, verdict, ... } and writes receipts.
// Verdicts: PASS | FAIL | BLOCKED. Nothing is inferred from a process listing alone.
import { runProbe, PROBES, parseSvStatus } from "./probes.mjs";
import { INVENTORY_SCRIPT, parseInventory, diagnose } from "./doctor.mjs";
import { sshArgs } from "./transport.mjs";

const sleep = (ms, clock) => (clock?.sleep ? clock.sleep(ms) : new Promise((r) => setTimeout(r, ms)));
const now = (clock) => (clock?.now ? clock.now() : Date.now());

function svcDir(service) {
  return `"$PREFIX/var/service/${service.replace(/[^\w.-]/g, "")}"`;
}

/** Probe every drivable transport for a device; gate A requires an external transport to PASS. */
export async function verifyDevice(ctx, deviceId, { probes = Object.keys(PROBES), transports } = {}) {
  const dev = ctx.device(deviceId);
  const results = [];
  for (const t of transports ?? dev.transports) {
    for (const id of probes) {
      ctx.ledger.record({ device: deviceId, scenario: `probe:${id}`, state: "REQUESTED", transport: t.id });
      const r = await runProbe(t, id, ctx.flags);
      ctx.ledger.record({ device: deviceId, scenario: `probe:${id}`, state: r.verdict === "PASS" ? "VERIFIED" : r.verdict === "BLOCKED" ? "BLOCKED" : "FAILED", verdict: r.verdict, transport: t.id, exit_code: r.exit_code ?? null, actual: r.actual ?? null, detail: r.detail ?? null });
      results.push({ transport: t.id, external: t.external, ...r });
    }
  }
  const externalShell = results.filter((r) => r.probe === "shell" && r.external && r.verdict === "PASS");
  const identity = results.find((r) => r.probe === "identity" && r.verdict === "PASS");
  const expect = dev.expect_model;
  const identityOk = identity && (!expect || identity.actual.model === expect);
  const gateA = externalShell.length && identityOk ? "PASS" : results.some((r) => r.probe === "shell" && r.verdict === "FAIL") ? "FAIL" : "BLOCKED";
  const out = { scenario: "verify", device: deviceId, gate_A: gateA, identity: identity?.actual ?? null, identity_matches_expected: identityOk ? true : expect ? false : null, results };
  ctx.ledger.record({ device: deviceId, scenario: "verify", state: gateA === "PASS" ? "VERIFIED" : gateA, verdict: gateA, expected: { external_shell: true, model: expect ?? null }, actual: { external_shell_transports: externalShell.map((r) => r.transport), model: identity?.actual?.model ?? null } });
  return out;
}

/** Find a channel that is verified right now and does not depend on `service`. */
export async function secondaryChannel(ctx, deviceId, service) {
  const dev = ctx.device(deviceId);
  for (const t of dev.transports) {
    if (t.manual || !t.external) continue;
    if ((t.carries ?? []).includes(service)) continue;
    const r = await runProbe(t, "shell", ctx.flags);
    ctx.ledger.record({ device: deviceId, scenario: "secondary-channel-check", state: r.verdict === "PASS" ? "VERIFIED" : "FAILED", verdict: r.verdict, transport: t.id, detail: `independent of ${service}` });
    if (r.verdict === "PASS") return t;
  }
  return null;
}

async function svStatus(t, service) {
  const res = await t.exec(`sv status ${svcDir(service)} 2>&1 | head -1`);
  return parseSvStatus(res.stdout.trim());
}

async function instanceCount(t, pattern) {
  const res = await t.exec(`pgrep -f '${pattern}' 2>/dev/null | wc -l`);
  return Number(res.stdout.trim()) || 0;
}

/** Gate B: restart a supervised service only through a verified channel that does not depend on it. */
export async function safeRestart(ctx, deviceId, service, { pattern, timeoutS = 60 } = {}) {
  const t = await secondaryChannel(ctx, deviceId, service);
  if (!t) {
    const detail = `no verified external channel independent of ${service}; refusing restart (would risk the only recovery channel)`;
    ctx.ledger.record({ device: deviceId, scenario: `restart:${service}`, state: "BLOCKED", verdict: "BLOCKED", detail });
    return { scenario: "restart", device: deviceId, service, verdict: "BLOCKED", detail };
  }
  const before = await svStatus(t, service);
  ctx.ledger.record({ device: deviceId, scenario: `restart:${service}`, state: "REQUESTED", transport: t.id, command: `sv restart <service>/${service}`, actual: { before } });
  const res = await t.exec(`sv restart ${svcDir(service)} 2>&1 | head -1`);
  ctx.ledger.record({ device: deviceId, scenario: `restart:${service}`, state: "EXECUTED", transport: t.id, exit_code: res.exit_code, actual: res.stdout.trim().slice(0, 200) });
  const t0 = now(ctx.clock);
  let after = null, count = null;
  while (now(ctx.clock) - t0 < timeoutS * 1000) {
    await sleep(2000, ctx.clock);
    after = await svStatus(t, service);
    if (after?.state === "run" && after.pid && after.pid !== before?.pid) break;
  }
  if (pattern) count = await instanceCount(t, pattern);
  const ok = after?.state === "run" && after.pid && after.pid !== before?.pid && (count === null || count === 1);
  const verdict = ok ? "PASS" : "FAIL";
  ctx.ledger.record({ device: deviceId, scenario: `restart:${service}`, state: ok ? "VERIFIED" : "FAILED", verdict, transport: t.id, expected: { state: "run", new_pid: true, instances: pattern ? 1 : null }, actual: { before, after, instances: count } });
  return { scenario: "restart", device: deviceId, service, verdict, via: t.id, before, after, instances: count };
}

/** Gate E: SIGKILL the service's main process; exactly one supervisor-owned restart, no duplicates. */
export async function crashTest(ctx, deviceId, service, { pattern, timeoutS = 60 } = {}) {
  if (!ctx.flags.yes) {
    return { scenario: "crashtest", device: deviceId, service, verdict: "BLOCKED", detail: "destructive: re-run with --yes" };
  }
  const t = await secondaryChannel(ctx, deviceId, service);
  if (!t) {
    const detail = `no verified external channel independent of ${service}`;
    ctx.ledger.record({ device: deviceId, scenario: `crashtest:${service}`, state: "BLOCKED", verdict: "BLOCKED", detail });
    return { scenario: "crashtest", device: deviceId, service, verdict: "BLOCKED", detail };
  }
  const before = await svStatus(t, service);
  if (!before?.pid) {
    ctx.ledger.record({ device: deviceId, scenario: `crashtest:${service}`, state: "BLOCKED", verdict: "BLOCKED", actual: { before }, detail: "service not running under runit" });
    return { scenario: "crashtest", device: deviceId, service, verdict: "BLOCKED", before, detail: "service not running under runit" };
  }
  const countBefore = pattern ? await instanceCount(t, pattern) : null;
  ctx.ledger.record({ device: deviceId, scenario: `crashtest:${service}`, state: "REQUESTED", transport: t.id, command: `kill -9 <pid of ${service}>`, actual: { before, instances: countBefore } });
  const res = await t.exec(`kill -9 ${Number(before.pid)} 2>&1; echo rc=$?`);
  ctx.ledger.record({ device: deviceId, scenario: `crashtest:${service}`, state: "EXECUTED", transport: t.id, exit_code: res.exit_code, actual: res.stdout.trim() });
  const t0 = now(ctx.clock);
  let after = null, recoveredMs = null;
  while (now(ctx.clock) - t0 < timeoutS * 1000) {
    await sleep(1000, ctx.clock);
    after = await svStatus(t, service);
    if (after?.state === "run" && after.pid && after.pid !== before.pid) {
      recoveredMs = now(ctx.clock) - t0;
      break;
    }
  }
  await sleep(5000, ctx.clock); // let any competing restarter show itself
  const countAfter = pattern ? await instanceCount(t, pattern) : null;
  const dup = countAfter !== null && countBefore !== null && countAfter > Math.max(1, countBefore);
  const ok = recoveredMs !== null && !dup;
  const verdict = ok ? "PASS" : "FAIL";
  ctx.ledger.record({ device: deviceId, scenario: `crashtest:${service}`, state: ok ? "VERIFIED" : "FAILED", verdict, transport: t.id, expected: { recovered: true, duplicates: false }, actual: { after, recovered_ms: recoveredMs, instances_before: countBefore, instances_after: countAfter }, detail: dup ? "duplicate process accumulation: more than one restarter owns this daemon" : null });
  const detail = dup ? "duplicate process accumulation: more than one restarter owns this daemon" : recoveredMs === null ? "not restarted within timeout: no supervisor owns it" : null;
  return { scenario: "crashtest", device: deviceId, service, verdict, before, after, recovered_ms: recoveredMs, instances_before: countBefore, instances_after: countAfter, detail };
}

/**
 * Gate C: independent periodic probes for `minutes`. Run screen-locked/backgrounded; the operator may
 * toggle Wi-Fi/mobile during the run. Every outage is measured. Boot id must not change unless --allow-reboot.
 */
export async function soak(ctx, deviceId, { minutes = 60, intervalS = 60, maxOutageS = 300 } = {}) {
  const dev = ctx.device(deviceId);
  const drivable = dev.transports.filter((t) => !t.manual && t.external);
  if (!drivable.length) return { scenario: "soak", device: deviceId, verdict: "BLOCKED", detail: "no drivable external transport configured" };
  const t0 = now(ctx.clock);
  const end = t0 + minutes * 60_000;
  const beats = [];
  let bootId = null, bootChanged = false, downSince = null;
  const outages = [];
  while (now(ctx.clock) < end) {
    const at = now(ctx.clock);
    const per = {};
    for (const t of drivable) {
      const r = await runProbe(t, "identity", ctx.flags);
      per[t.id] = r.verdict;
      if (r.verdict === "PASS") {
        if (bootId && r.actual.boot_id !== bootId) bootChanged = true;
        bootId = r.actual.boot_id;
      }
    }
    const up = Object.values(per).some((v) => v === "PASS");
    if (!up && downSince === null) downSince = at;
    if (up && downSince !== null) {
      outages.push({ from: new Date(downSince).toISOString(), seconds: Math.round((at - downSince) / 1000) });
      downSince = null;
    }
    beats.push({ at: new Date(at).toISOString(), up, per });
    ctx.ledger.record({ device: deviceId, scenario: "soak:heartbeat", state: up ? "VERIFIED" : "FAILED", verdict: up ? "PASS" : "FAIL", actual: per });
    await sleep(intervalS * 1000, ctx.clock);
  }
  if (downSince !== null) outages.push({ from: new Date(downSince).toISOString(), seconds: Math.round((now(ctx.clock) - downSince) / 1000), unrecovered: true });
  const longest = Math.max(0, ...outages.map((o) => o.seconds));
  const problems = [];
  if (outages.some((o) => o.unrecovered)) problems.push("ended while unreachable");
  if (longest > maxOutageS) problems.push(`outage ${longest}s exceeds ${maxOutageS}s`);
  if (bootChanged && !ctx.flags.allow_reboot) problems.push("device rebooted during soak");
  if (beats.length < 2) problems.push("too few heartbeats");
  const verdict = problems.length ? "FAIL" : "PASS";
  const summary = { scenario: "soak", device: deviceId, verdict, minutes, interval_s: intervalS, heartbeats: beats.length, up: beats.filter((b) => b.up).length, outages, longest_outage_s: longest, boot_changed: bootChanged, detail: problems.join("; ") || null };
  ctx.ledger.record({ device: deviceId, scenario: "soak", state: verdict === "PASS" ? "VERIFIED" : "FAILED", verdict, expected: { minutes, max_outage_s: maxOutageS }, actual: { heartbeats: beats.length, up: summary.up, outages, longest_outage_s: longest, boot_changed: bootChanged } });
  return summary;
}

/** Reboot recovery: record boot id, operator reboots, wait for a new boot id, then check supervision. */
export async function rebootRecovery(ctx, deviceId, { timeoutS = 900, pollS = 15 } = {}) {
  const dev = ctx.device(deviceId);
  const t = dev.transports.find((x) => !x.manual && x.external);
  if (!t) return { scenario: "reboot", device: deviceId, verdict: "BLOCKED", detail: "no drivable external transport" };
  const first = await runProbe(t, "identity", ctx.flags);
  if (first.verdict !== "PASS") return { scenario: "reboot", device: deviceId, verdict: "BLOCKED", detail: "device not reachable before reboot" };
  const bootBefore = first.actual.boot_id;
  ctx.ledger.record({ device: deviceId, scenario: "reboot", state: "REQUESTED", transport: t.id, actual: { boot_id_before: bootBefore }, detail: "operator: reboot the phone now and do NOT unlock it" });
  ctx.say?.(`Reboot ${deviceId} now (leave it locked). Waiting up to ${timeoutS}s for it to come back…`);
  const t0 = now(ctx.clock);
  let back = null;
  while (now(ctx.clock) - t0 < timeoutS * 1000) {
    await sleep(pollS * 1000, ctx.clock);
    const r = await runProbe(t, "identity", ctx.flags);
    if (r.verdict === "PASS" && r.actual.boot_id !== bootBefore) {
      back = { r, ms: now(ctx.clock) - t0 };
      break;
    }
  }
  if (!back) {
    ctx.ledger.record({ device: deviceId, scenario: "reboot", state: "FAILED", verdict: "FAIL", detail: "no new boot observed within timeout (unreachable or not rebooted)" });
    return { scenario: "reboot", device: deviceId, verdict: "FAIL", detail: "no new boot observed within timeout" };
  }
  const sup = await runProbe(t, "supervision", ctx.flags);
  const verdict = sup.verdict === "PASS" ? "PASS" : "FAIL";
  ctx.ledger.record({ device: deviceId, scenario: "reboot", state: verdict === "PASS" ? "VERIFIED" : "FAILED", verdict, transport: t.id, actual: { boot_id_after: back.r.actual.boot_id, recovered_ms: back.ms, supervision: sup.actual }, detail: sup.detail ?? null });
  return { scenario: "reboot", device: deviceId, verdict, recovered_ms: back.ms, supervision: sup };
}

/** Cross-device command path (scenario 3): run on A an ssh to B using A's own per-peer key. */
export async function crossDevice(ctx, fromId, toId) {
  const from = ctx.device(fromId);
  const peer = from.peers?.[toId];
  if (!peer) return { scenario: "cross", from: fromId, to: toId, verdict: "BLOCKED", detail: `no peers.${toId} entry for ${fromId} (authorise a dedicated key first)` };
  const t = from.transports.find((x) => !x.manual && x.external);
  if (!t) return { scenario: "cross", from: fromId, to: toId, verdict: "BLOCKED", detail: `no drivable transport to ${fromId}` };
  const nonce = Math.random().toString(36).slice(2);
  const args = sshArgs({ ...peer, type: "ssh" }).map((a) => `'${a.replace(/'/g, "'\\''")}'`).join(" ");
  const script = `echo 'echo xnonce=${nonce}; getprop ro.product.model' | ssh ${args} 2>&1 | tail -3`;
  ctx.ledger.record({ device: fromId, scenario: `cross:${fromId}->${toId}`, state: "REQUESTED", transport: t.id, command: `ssh <${toId}> (from ${fromId})` });
  const res = await t.exec(script);
  const ok = res.stdout.includes(`xnonce=${nonce}`);
  const model = res.stdout.split("\n").find((l) => l && !l.startsWith("xnonce="))?.trim() ?? null;
  const expect = ctx.device(toId).expect_model;
  const verdict = ok && (!expect || model === expect) ? "PASS" : "FAIL";
  ctx.ledger.record({ device: fromId, scenario: `cross:${fromId}->${toId}`, state: verdict === "PASS" ? "VERIFIED" : "FAILED", verdict, transport: t.id, expected: { nonce: true, model: expect ?? null }, actual: { nonce: ok, model }, detail: ok ? null : res.stdout.slice(-300) });
  return { scenario: "cross", from: fromId, to: toId, verdict, model };
}

/** Doctor: read-only inventory over a transport, then lifecycle diagnosis. */
export async function doctor(ctx, deviceId) {
  const dev = ctx.device(deviceId);
  const t = dev.transports.find((x) => !x.manual);
  if (!t) return { scenario: "doctor", device: deviceId, verdict: "BLOCKED", detail: "no drivable transport" };
  const res = await t.exec(INVENTORY_SCRIPT);
  const inv = parseInventory(res.stdout);
  const findings = diagnose(inv);
  const verdict = findings.some((f) => f.severity === "error") ? "FAIL" : "PASS";
  ctx.ledger.record({ device: deviceId, scenario: "doctor", state: verdict === "PASS" ? "VERIFIED" : "FAILED", verdict, transport: t.id, actual: { services: inv.services, launchers: inv.launchers, process_count: inv.procs.length, listen: inv.listen }, detail: findings.map((f) => `${f.code}: ${f.msg}`).join(" | ") || null });
  return { scenario: "doctor", device: deviceId, verdict, inventory: inv, findings };
}
