// Transports carry a shell script to a device and return { exit_code, stdout, stderr, ms }.
//   ssh:    OpenSSH client, key-only (BatchMode), strict host keys, script on stdin (no quoting games)
//   local:  run on this host (CI and on-device self-checks; never counts as an external command)
//   fake:   deterministic in-memory device for tests
//   manual: a channel the harness cannot drive (e.g. vendor relay); recorded, never auto-passed
import { spawn } from "node:child_process";
import { homedir } from "node:os";

const expand = (p) => (p && p.startsWith("~/") ? homedir() + p.slice(1) : p);

export function sshArgs(t) {
  const args = [
    "-o", "BatchMode=yes", // never prompt for passwords
    "-o", "StrictHostKeyChecking=yes", // host key must already be pinned in known_hosts
    "-o", `ConnectTimeout=${t.connect_timeout_s ?? 10}`,
    "-o", "ServerAliveInterval=5",
    "-o", "ServerAliveCountMax=2",
    "-o", "IdentitiesOnly=yes",
    "-o", "ForwardAgent=no",
    "-o", "ClearAllForwardings=yes",
  ];
  if (t.identity) args.push("-i", expand(t.identity));
  if (t.known_hosts) args.push("-o", `UserKnownHostsFile=${expand(t.known_hosts)}`);
  if (t.port) args.push("-p", String(t.port));
  args.push(t.user ? `${t.user}@${t.host}` : t.host, "sh -s");
  return args;
}

function run(cmd, args, script, timeoutMs) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    const p = spawn(cmd, args, { stdio: ["pipe", "pipe", "pipe"] });
    let stdout = "", stderr = "", done = false;
    const timer = setTimeout(() => {
      if (!done) {
        p.kill("SIGKILL");
        stderr += `\n[harness] timeout after ${timeoutMs} ms`;
      }
    }, timeoutMs);
    p.stdout.on("data", (d) => (stdout += d));
    p.stderr.on("data", (d) => (stderr += d));
    p.on("error", (e) => {
      stderr += String(e);
    });
    p.on("close", (code, signal) => {
      done = true;
      clearTimeout(timer);
      resolve({ exit_code: code ?? (signal ? 128 : 1), stdout, stderr, ms: Date.now() - t0 });
    });
    p.stdin.end(script);
  });
}

export function makeTransport(t, opts = {}) {
  const timeoutMs = (t.timeout_s ?? opts.timeout_s ?? 30) * 1000;
  switch (t.type) {
    case "ssh":
      return { ...t, external: true, exec: (script) => run("ssh", sshArgs(t), script, timeoutMs) };
    case "local":
      return { ...t, external: false, exec: (script) => run("sh", ["-s"], script, timeoutMs) };
    case "fake":
      if (!opts.fake) throw new Error("fake transport requires opts.fake");
      return { ...t, external: true, exec: async (script) => opts.fake.exec(t.id, script) };
    case "manual":
      return { ...t, external: true, manual: true, exec: async () => ({ exit_code: null, stdout: "", stderr: "manual channel: not drivable by harness", ms: 0 }) };
    default:
      throw new Error(`unknown transport type ${t.type}`);
  }
}
