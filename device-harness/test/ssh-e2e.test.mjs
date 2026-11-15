// End-to-end over a REAL OpenSSH server on 127.0.0.1 with a stub `getprop` standing in for Android.
// Exercises the actual ssh client flags, host-key pinning, key-only auth and stdin script transport.
// Skips when sshd is not installed. This is a transport test, not a phone test.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn, execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, writeFileSync, readFileSync, chmodSync, mkdirSync } from "node:fs";
import { tmpdir, userInfo } from "node:os";
import { join } from "node:path";
import { makeTransport } from "../lib/transport.mjs";
import { Ledger } from "../lib/evidence.mjs";
import { verifyDevice } from "../lib/scenarios.mjs";

const SSHD = ["/usr/sbin/sshd", "/usr/bin/sshd"].find(existsSync);

test("ssh e2e: key-only external command with pinned host key passes gate A; wrong host key fails", { skip: !SSHD && "sshd not installed" }, async () => {
  const d = mkdtempSync(join(tmpdir(), "fe-sshd-"));
  const stub = join(d, "stub");
  mkdirSync(stub);
  writeFileSync(join(stub, "getprop"), `#!/bin/sh
case "$1" in
  ro.product.model) echo SM-S938U1 ;;
  ro.build.version.release) echo 16 ;;
  ro.build.version.sdk) echo 36 ;;
  ro.serialno) echo TESTSERIAL ;;
esac
`);
  chmodSync(join(stub, "getprop"), 0o755);
  execFileSync("ssh-keygen", ["-q", "-t", "ed25519", "-N", "", "-f", join(d, "host")]);
  execFileSync("ssh-keygen", ["-q", "-t", "ed25519", "-N", "", "-f", join(d, "client")]);
  execFileSync("ssh-keygen", ["-q", "-t", "ed25519", "-N", "", "-f", join(d, "other-host")]);
  const pub = readFileSync(join(d, "client.pub"), "utf8").trim();
  writeFileSync(join(d, "authorized_keys"), `environment="PATH=${stub}:/usr/bin:/bin",no-port-forwarding,no-agent-forwarding,no-X11-forwarding ${pub}\n`);
  chmodSync(join(d, "authorized_keys"), 0o600);
  const port = 20000 + Math.floor(Math.random() * 20000);
  writeFileSync(join(d, "sshd_config"), [
    `Port ${port}`, "ListenAddress 127.0.0.1", `HostKey ${join(d, "host")}`, `AuthorizedKeysFile ${join(d, "authorized_keys")}`,
    "PasswordAuthentication no", "KbdInteractiveAuthentication no", "PubkeyAuthentication yes", "PermitRootLogin prohibit-password",
    "PermitUserEnvironment yes", "StrictModes no", "UsePAM no", `PidFile ${join(d, "sshd.pid")}`, "LogLevel ERROR",
  ].join("\n") + "\n");
  const hostPub = readFileSync(join(d, "host.pub"), "utf8").trim().split(" ").slice(0, 2).join(" ");
  const otherPub = readFileSync(join(d, "other-host.pub"), "utf8").trim().split(" ").slice(0, 2).join(" ");
  writeFileSync(join(d, "known_hosts"), `[127.0.0.1]:${port} ${hostPub}\n`);
  writeFileSync(join(d, "wrong_known_hosts"), `[127.0.0.1]:${port} ${otherPub}\n`);
  try { mkdirSync("/run/sshd", { recursive: true }); } catch { /* CI creates it with sudo */ }
  const sshd = spawn(SSHD, ["-D", "-e", "-f", join(d, "sshd_config")], { stdio: ["ignore", "ignore", "pipe"] });
  let sshdErr = "";
  sshd.stderr.on("data", (x) => (sshdErr += x));
  try {
    const { connect } = await import("node:net");
    for (let i = 0; i < 50; i++) {
      const up = await new Promise((r) => { const c = connect(port, "127.0.0.1", () => { c.end(); r(true); }); c.on("error", () => r(false)); });
      if (up) break;
      await new Promise((r) => setTimeout(r, 100));
    }
    const user = userInfo().username;
    const base = { id: "s25-ssh", type: "ssh", host: "127.0.0.1", port, user, identity: join(d, "client"), carries: ["sshd"] };
    const ledger = new Ledger(join(d, "ledger.jsonl"));
    const good = { s25: { expect_model: "SM-S938U1", transports: [makeTransport({ ...base, known_hosts: join(d, "known_hosts") })] } };
    const r = await verifyDevice({ ledger, flags: {}, device: (id) => good[id] }, "s25", { probes: ["identity", "shell"] });
    assert.equal(r.gate_A, "PASS", JSON.stringify(r.results) + sshdErr);
    assert.equal(r.identity.model, "SM-S938U1");
    assert.ok(!readFileSync(join(d, "ledger.jsonl"), "utf8").includes("127.0.0.1"), "addresses redacted in receipts");

    const bad = { s25: { expect_model: "SM-S938U1", transports: [makeTransport({ ...base, known_hosts: join(d, "wrong_known_hosts") })] } };
    const r2 = await verifyDevice({ ledger, flags: {}, device: (id) => bad[id] }, "s25", { probes: ["shell"] });
    assert.equal(r2.gate_A, "FAIL");
    assert.match(r2.results[0].detail, /host key|REMOTE HOST IDENTIFICATION|Host key verification failed/i);
    assert.deepEqual(ledger.verifyChain(), []);
  } finally {
    sshd.kill("SIGTERM");
  }
});
