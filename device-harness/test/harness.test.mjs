// Deterministic tests for device-harness. No phone, no network. Run: node --test device-harness/test/
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync, chmodSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync, spawnSync } from "node:child_process";
import { FakeClock, FakeDevice } from "./fake-device.mjs";
import { makeTransport, sshArgs } from "../lib/transport.mjs";
import { Ledger, redact } from "../lib/evidence.mjs";
import { verifyDevice, safeRestart, crashTest, soak, rebootRecovery, doctor, crossDevice } from "../lib/scenarios.mjs";
import { parseSvStatus, PROBES } from "../lib/probes.mjs";
import { parseInventory, diagnose, INVENTORY_SCRIPT } from "../lib/doctor.mjs";
import { renderReport, deviceStatus } from "../lib/report.mjs";

const here = new URL(".", import.meta.url).pathname;
const tmp = () => mkdtempSync(join(tmpdir(), "fe-dev-"));

function setup({ transports = ["ssh-tailnet", "dc"], carries = { "ssh-tailnet": ["sshd"], dc: ["kora-desktop-commander-keeper"] }, device = {}, flags = {}, expect_model = "SM-S938U1" } = {}) {
  const clock = new FakeClock();
  const dev = new FakeDevice({ clock, ...device });
  const ledger = new Ledger(join(tmp(), "ledger.jsonl"));
  const ts = transports.map((id) => makeTransport({ id, type: "fake", carries: carries[id] ?? [] }, { fake: dev }));
  const cfg = { s25: { id: "s25", expect_model, transports: ts } };
  const ctx = { ledger, clock, flags, device: (id) => cfg[id] };
  return { clock, dev, ledger, ctx, cfg };
}

test("gate A: external authenticated shell + matching identity passes; receipts chain", async () => {
  const { ctx, ledger } = setup();
  const r = await verifyDevice(ctx, "s25", { probes: ["identity", "shell"] });
  assert.equal(r.gate_A, "PASS");
  assert.equal(r.identity.model, "SM-S938U1");
  assert.deepEqual(ledger.verifyChain(), []);
  assert.ok(ledger.all().some((x) => x.state === "REQUESTED") && ledger.all().some((x) => x.state === "VERIFIED"));
});

test("gate A: wrong device identity is not a pass", async () => {
  const { ctx } = setup({ expect_model: "SM-S948U1" });
  const r = await verifyDevice(ctx, "s25", { probes: ["identity", "shell"] });
  assert.notEqual(r.gate_A, "PASS");
  assert.equal(r.identity_matches_expected, false);
});

test("gate A: a local (on-device) shell never counts as an external command", async () => {
  const { ctx, cfg } = setup();
  cfg.s25.transports = [makeTransport({ id: "self", type: "local" })];
  const r = await verifyDevice(ctx, "s25", { probes: ["shell"] });
  assert.notEqual(r.gate_A, "PASS");
});

test("gate B: restart refused when the only channel depends on the service", async () => {
  const { ctx } = setup({ transports: ["ssh-tailnet"] });
  const r = await safeRestart(ctx, "s25", "sshd");
  assert.equal(r.verdict, "BLOCKED");
  assert.match(r.detail, /only recovery channel/);
});

test("gate B: restart via an independent verified channel yields a new pid and one instance", async () => {
  const { ctx, dev } = setup();
  const before = dev.services.sshd.pid;
  const r = await safeRestart(ctx, "s25", "sshd", { pattern: "[s]shd -D" });
  assert.equal(r.verdict, "PASS");
  assert.equal(r.via, "dc");
  assert.notEqual(r.after.pid, before);
  assert.equal(r.instances, 1);
});

test("gate E: crash test needs --yes", async () => {
  const { ctx } = setup();
  assert.equal((await crashTest(ctx, "s25", "sshd")).verdict, "BLOCKED");
});

test("gate E: single supervisor recovers a SIGKILLed daemon without duplicates", async () => {
  const { ctx } = setup({ flags: { yes: true } });
  const r = await crashTest(ctx, "s25", "sshd", { pattern: "[s]shd -D" });
  assert.equal(r.verdict, "PASS", r.detail ?? "");
  assert.ok(r.recovered_ms > 0);
  assert.equal(r.instances_after, 1);
});

test("gate E: a competing restarter (second launch path) is caught as duplicate accumulation", async () => {
  const { ctx } = setup({ flags: { yes: true }, device: { rogueRestarter: true } });
  const r = await crashTest(ctx, "s25", "sshd", { pattern: "[s]shd -D" });
  assert.equal(r.verdict, "FAIL");
  assert.match(r.detail, /duplicate/);
  assert.equal(r.instances_after, 2);
});

test("gate C: soak measures a short network handoff and passes", async () => {
  const { ctx, dev, clock } = setup();
  const t0 = clock.now();
  dev.outages.push({ transport: "ssh-tailnet", from: t0 + 10 * 60_000, to: t0 + 12 * 60_000 }, { transport: "dc", from: t0 + 10 * 60_000, to: t0 + 12 * 60_000 });
  const r = await soak(ctx, "s25", { minutes: 60, intervalS: 60, maxOutageS: 300 });
  assert.equal(r.verdict, "PASS", r.detail ?? "");
  assert.equal(r.outages.length, 1);
  assert.ok(r.longest_outage_s >= 120 && r.longest_outage_s <= 180);
  assert.ok(r.heartbeats >= 59);
});

test("gate C: an outage longer than the limit fails the soak", async () => {
  const { ctx, dev, clock } = setup();
  const t0 = clock.now();
  for (const tr of ["ssh-tailnet", "dc"]) dev.outages.push({ transport: tr, from: t0 + 5 * 60_000, to: t0 + 20 * 60_000 });
  const r = await soak(ctx, "s25", { minutes: 60, intervalS: 60, maxOutageS: 300 });
  assert.equal(r.verdict, "FAIL");
  assert.match(r.detail, /exceeds/);
});

test("gate C: an unexpected reboot during soak fails it", async () => {
  const { ctx, dev, clock } = setup();
  dev.reboot(clock.now() + 30 * 60_000);
  const r = await soak(ctx, "s25", { minutes: 60, intervalS: 60 });
  assert.equal(r.verdict, "FAIL");
  assert.match(r.detail, /rebooted/);
});

test("reboot recovery: new boot id observed and supervision healthy", async () => {
  const { ctx, dev, clock } = setup();
  dev.reboot(clock.now() + 3 * 60_000);
  const r = await rebootRecovery(ctx, "s25", { timeoutS: 900, pollS: 15 });
  assert.equal(r.verdict, "PASS", r.detail ?? "");
  assert.ok(r.recovered_ms >= 3 * 60_000);
});

test("gate D: screen observation and input are separate; input requires explicit opt-in", async () => {
  const { ctx } = setup();
  const r = await verifyDevice(ctx, "s25", { probes: ["screen_observe", "input"], transports: [ctx.device("s25").transports[0]] });
  assert.equal(r.results.find((x) => x.probe === "screen_observe").verdict, "PASS");
  assert.equal(r.results.find((x) => x.probe === "input").verdict, "BLOCKED");
  const { ctx: ctx2 } = setup({ flags: { allow_input: true } });
  const r2 = await verifyDevice(ctx2, "s25", { probes: ["input"], transports: [ctx2.device("s25").transports[0]] });
  assert.equal(r2.results[0].verdict, "PASS");
});

test("gate D: without Shizuku/rish, UI gates are BLOCKED, never PASS", async () => {
  const { ctx } = setup({ device: { rish: false }, flags: { allow_input: true } });
  const r = await verifyDevice(ctx, "s25", { probes: ["screen_observe", "input", "privilege"], transports: [ctx.device("s25").transports[0]] });
  assert.ok(r.results.every((x) => x.verdict === "BLOCKED"));
});

test("phantom process killer probe flags an active killer", async () => {
  const { ctx } = setup({ device: { phantomKillerOn: true } });
  const r = await verifyDevice(ctx, "s25", { probes: ["phantom_killer"], transports: [ctx.device("s25").transports[0]] });
  assert.equal(r.results[0].verdict, "FAIL");
  assert.match(r.results[0].detail, /phantom process killer ACTIVE/);
});

test("cross-device path is BLOCKED until a dedicated peer key is configured", async () => {
  const { ctx } = setup();
  const r = await crossDevice(ctx, "s25", "s26");
  assert.equal(r.verdict, "BLOCKED");
});

test("doctor flags duplicate runsvdir, duplicate sshd launch paths and cron restarters", async () => {
  const { ctx, dev } = setup();
  dev.inventory = [
    "inv_version=1", "bin_sshd=yes", "bin_sv=yes",
    "launcher /data/data/com.termux/files/home/.termux/boot/00-kora-bootstrap :: runsvdir,sshd",
    "launcher /data/data/com.termux/files/home/.local/bin/pf-recover-remote :: desktop-commander,sshd",
    "cron_matching_lines=1",
    "service sshd :: down_file=no :: run: /data/data/com.termux/files/usr/var/service/sshd: (pid 9338) 40s",
    "service kora-desktop-commander-keeper :: down_file=no :: down: /x/kora-desktop-commander-keeper: 3s, normally up",
    "proc 100 ppid=1 :: runsvdir -P /data/data/com.termux/files/usr/var/service",
    "proc 101 ppid=50 :: runsvdir /data/data/com.termux/files/usr/var/service",
    "proc 9338 ppid=102 :: sshd -D -e",
    "listen_hex 1F56 10234",
    "inv_end=1",
  ].join("\n");
  const r = await doctor(ctx, "s25");
  const codes = r.findings.map((f) => f.code);
  assert.equal(r.verdict, "FAIL");
  for (const c of ["MULTIPLE_RUNSVDIR", "MULTIPLE_LAUNCH_PATHS", "CRON_RESTARTER", "SERVICE_NOT_RUNNING"]) assert.ok(codes.includes(c), `${c} in ${codes}`);
  assert.equal(r.inventory.listen[0].port, 8022);
  const doctorReceipt = ctx.ledger.all().find((x) => x.scenario === "doctor");
  assert.ok(!JSON.stringify(doctorReceipt).includes("/data/data/com.termux/files/home"), "home path redacted");
});

test("sv status parsing", () => {
  assert.deepEqual(parseSvStatus("run: /data/data/com.termux/files/usr/var/service/sshd: (pid 10665) 22s"), { name: "sshd", state: "run", pid: 10665, uptime_s: 22 });
  assert.equal(parseSvStatus("down: /x/sshd: 3s, normally up").state, "down");
  assert.equal(parseSvStatus("fail: sshd: runsv not running").state, "fail");
});

test("redaction removes tokens, keys, tailnet/IP addresses and Termux home paths", () => {
  const s = redact("token=ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ012345 at 100.101.5.7 and 192.168.1.20 in /data/data/com.termux/files/home/.ssh sk-abcdefghijklmnopqrstuvwxyz Authorization: Bearer abcdefghijklmnop1234");
  for (const leak of ["ghp_", "100.101.5.7", "192.168.1.20", "/data/data/com.termux/files/home", "sk-abc", "abcdefghijklmnop1234"]) assert.ok(!s.includes(leak), `${leak} leaked: ${s}`);
});

test("ledger detects tampering", () => {
  const p = join(tmp(), "l.jsonl");
  const l = new Ledger(p);
  l.record({ device: "s25", scenario: "x", state: "VERIFIED", verdict: "PASS" });
  l.record({ device: "s25", scenario: "y", state: "FAILED", verdict: "FAIL" });
  writeFileSync(p, readFileSync(p, "utf8").replace('"verdict":"FAIL"', '"verdict":"PASS"'));
  assert.ok(new Ledger(p).verifyChain().length > 0);
});

test("ssh transport is key-only, pinned host keys, no forwarding", () => {
  const a = sshArgs({ host: "s25.example.ts.net", port: 8022, user: "u0_a1", identity: "~/.ssh/fe_claude_s25" });
  const s = a.join(" ");
  for (const x of ["BatchMode=yes", "StrictHostKeyChecking=yes", "ForwardAgent=no", "ClearAllForwardings=yes", "IdentitiesOnly=yes", "-p 8022"]) assert.ok(s.includes(x), x);
  assert.equal(a.at(-1), "sh -s");
});

test("report: gates without receipts are NOT RUN and the overall verdict is never SHIP without them", async () => {
  const { ctx, ledger } = setup();
  await verifyDevice(ctx, "s25", { probes: ["identity", "shell"] });
  const md = renderReport(ledger.all(), ["s25", "s26"], ledger.verifyChain());
  assert.match(md, /\| A \| Authenticated external command \| PASS \| NOT RUN \|/);
  assert.match(md, /Overall: PARTIAL/);
  assert.equal(deviceStatus(ledger.all(), "s26").last_verified_at, null);
});

test("inventory.sh runs read-only on a non-Termux host and parses", () => {
  const r = spawnSync("sh", ["-s"], { input: INVENTORY_SCRIPT, encoding: "utf8", env: { PATH: process.env.PATH, HOME: tmp(), PREFIX: tmp() } });
  assert.equal(r.status, 0, r.stderr);
  const inv = parseInventory(r.stdout);
  assert.ok(inv.complete);
  assert.equal(typeof inv.bins.sshd, "boolean");
});

function fakeTermux() {
  const home = tmp(), prefix = tmp(), bin = tmp();
  mkdirSync(join(prefix, "etc/ssh"), { recursive: true });
  mkdirSync(join(prefix, "var/service/sshd"), { recursive: true });
  writeFileSync(join(prefix, "var/service/sshd/down"), "");
  writeFileSync(join(prefix, "etc/ssh/sshd_config"), "Port 8022\n");
  mkdirSync(join(home, ".termux/boot"), { recursive: true });
  writeFileSync(join(home, ".termux/boot/00-kora-bootstrap"), "#!/bin/sh\nsshd\n");
  for (const [n, body] of [["pkg", "echo pkg $@ >> \"$HOME/calls\""], ["dpkg", "exit 0"], ["sv-enable", "rm -f \"$PREFIX/var/service/$1/down\"; echo sv-enable $1 >> \"$HOME/calls\""]]) {
    writeFileSync(join(bin, n), `#!/bin/sh\n${body}\n`);
    chmodSync(join(bin, n), 0o755);
  }
  return { home, prefix, env: { PATH: `${bin}:${process.env.PATH}`, HOME: home, PREFIX: prefix } };
}
const bootstrap = join(here, "../device/bootstrap.sh");

test("bootstrap: dry run changes nothing", () => {
  const f = fakeTermux();
  const r = spawnSync("sh", [bootstrap], { env: f.env, encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /\[PLAN\]/);
  assert.ok(existsSync(join(f.prefix, "var/service/sshd/down")), "runit sshd still disabled");
  assert.equal(readFileSync(join(f.prefix, "etc/ssh/sshd_config"), "utf8"), "Port 8022\n");
  assert.match(r.stdout, /duplicate-launch-candidate: .*00-kora-bootstrap/);
});

test("bootstrap --apply: backs up, enables runit sshd, refuses key-only without authorized_keys", () => {
  const f = fakeTermux();
  const r = spawnSync("sh", [bootstrap, "--apply"], { env: f.env, encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr + r.stdout);
  assert.ok(!existsSync(join(f.prefix, "var/service/sshd/down")), "runit sshd enabled");
  assert.doesNotMatch(readFileSync(join(f.prefix, "etc/ssh/sshd_config"), "utf8"), /PasswordAuthentication no/);
  assert.match(r.stdout, /SKIP key-only/);
  const backup = readFileSync(join(f.home, ".local/state/fe-dev/last-backup"), "utf8").trim();
  assert.ok(execFileSync("tar", ["-tf", backup]).toString().includes("sshd_config"));
  assert.match(readFileSync(join(f.home, ".termux/boot/00-kora-bootstrap"), "utf8"), /^sshd$/m, "duplicate launcher untouched without evidence");
});

test("bootstrap --apply with authorized_keys sets key-only; --disable-duplicates refuses stale evidence", () => {
  const f = fakeTermux();
  mkdirSync(join(f.home, ".ssh"), { recursive: true });
  writeFileSync(join(f.home, ".ssh/authorized_keys"), "ssh-ed25519 AAAAC3NzaTEST fe-claude-s25\n");
  const r = spawnSync("sh", [bootstrap, "--apply"], { env: f.env, encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  assert.match(readFileSync(join(f.prefix, "etc/ssh/sshd_config"), "utf8"), /PasswordAuthentication no/);
  const stale = join(f.home, "old.jsonl");
  writeFileSync(stale, JSON.stringify({ at: "2026-01-01T00:00:00Z", scenario: "secondary-channel-check", state: "VERIFIED" }) + "\n");
  const r2 = spawnSync("sh", [bootstrap, "--apply", "--disable-duplicates", stale], { env: f.env, encoding: "utf8" });
  assert.equal(r2.status, 3);
  assert.match(r2.stdout, /REFUSED/);
});

test("every probe declares a gate and a parser", () => {
  for (const [id, p] of Object.entries(PROBES)) assert.ok(p.gate && typeof p.parse === "function" && p.script, id);
});
