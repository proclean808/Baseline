// doctor: parse the read-only inventory and flag lifecycle conflicts (gate E preconditions).
import { readFileSync } from "node:fs";

export const INVENTORY_SCRIPT = readFileSync(new URL("../device/inventory.sh", import.meta.url), "utf8");

export function parseInventory(out) {
  const inv = { bins: {}, launchers: [], services: [], procs: [], listen: [], cron_matching_lines: 0, complete: false };
  for (const line of out.split("\n")) {
    let m;
    if ((m = line.match(/^bin_([\w-]+)=(yes|no)$/))) inv.bins[m[1]] = m[2] === "yes";
    else if ((m = line.match(/^launcher (.+?) :: (.+)$/))) inv.launchers.push({ path: m[1], starts: m[2].split(",") });
    else if ((m = line.match(/^service ([\w.-]+) :: down_file=(yes|no) :: (.*)$/))) inv.services.push({ name: m[1], down_file: m[2] === "yes", status: m[3] });
    else if ((m = line.match(/^proc (\d+) ppid=(\d*) :: (.*)$/))) inv.procs.push({ pid: Number(m[1]), ppid: m[2] ? Number(m[2]) : null, cmd: m[3].trim() });
    else if ((m = line.match(/^listen_hex ([0-9A-F]+) (\d+)$/i))) inv.listen.push({ port: parseInt(m[1], 16), uid: Number(m[2]) });
    else if ((m = line.match(/^cron_matching_lines=(\d+)$/))) inv.cron_matching_lines = Number(m[1]);
    else if (line === "inv_end=1") inv.complete = true;
  }
  inv.procs = dedupe(inv.procs);
  inv.listen = dedupeBy(inv.listen, (l) => `${l.port}:${l.uid}`);
  return inv;
}

const dedupe = (procs) => dedupeBy(procs, (p) => p.pid);
function dedupeBy(arr, key) {
  const seen = new Set();
  return arr.filter((x) => (seen.has(key(x)) ? false : (seen.add(key(x)), true)));
}

/** Findings that block a "single lifecycle owner" claim. Each has a severity and a recommended action. */
export function diagnose(inv) {
  const f = [];
  const add = (severity, code, msg, action) => f.push({ severity, code, msg, action });
  if (!inv.complete) add("error", "INVENTORY_INCOMPLETE", "inventory did not finish", "re-run doctor; check transport");

  const runsvdir = inv.procs.filter((p) => /^runsvdir\b|\/runsvdir\b/.test(p.cmd));
  if (runsvdir.length > 1) add("error", "MULTIPLE_RUNSVDIR", `${runsvdir.length} runsvdir processes (pids ${runsvdir.map((p) => p.pid).join(",")})`, "keep the one started by Termux service-daemon; remove other launch paths after a verified fallback");
  if (runsvdir.length === 0 && inv.services.length) add("error", "NO_RUNSVDIR", "runit service dirs exist but runsvdir is not running", "start via `service-daemon start` (single owner); then re-run doctor");

  const sshdListeners = inv.procs.filter((p) => /\bsshd\b.*-D/.test(p.cmd));
  if (sshdListeners.length > 1) add("error", "MULTIPLE_SSHD", `${sshdListeners.length} sshd listeners`, "let runit own sshd; remove manual/boot `sshd` launches after fallback verified");
  const portOwners = inv.listen.filter((l) => l.port === 8022);
  if (portOwners.length > 1) add("warn", "PORT_8022_SHARED", "port 8022 listed more than once (v4+v6 is normal; different uids is not)", "compare uids");

  const dc = inv.procs.filter((p) => /desktop-commander/.test(p.cmd) && /remote/.test(p.cmd));
  if (dc.length > 1) add("error", "MULTIPLE_DC_REMOTE", `${dc.length} Desktop Commander remote processes`, "one supervisor only; stop the extras after fallback verified");

  // Which daemons are started by more than one launch path?
  const starters = {};
  for (const l of inv.launchers) for (const s of l.starts) (starters[s] ??= []).push(l.path);
  for (const svc of inv.services) (starters[svc.name] ??= []).push(`runit:${svc.name}`);
  for (const [daemon, paths] of Object.entries(starters)) {
    const uniq = [...new Set(paths)];
    if (["sshd", "desktop-commander"].includes(daemon) && uniq.length > 1) add("warn", "MULTIPLE_LAUNCH_PATHS", `${daemon} referenced by ${uniq.length} launch paths: ${uniq.join(", ")}`, "designate one owner (runit); disable others only after a verified secondary channel");
  }
  if (inv.cron_matching_lines > 0) add("warn", "CRON_RESTARTER", `${inv.cron_matching_lines} crontab lines touch supervised daemons`, "cron must not restart runit-owned services");
  for (const s of inv.services) if (!/^run:/.test(s.status) && !s.down_file) add("error", "SERVICE_NOT_RUNNING", `service ${s.name}: ${s.status}`, `sv up ${s.name} (via a channel that does not depend on it)`);
  if (!inv.bins.sshd) add("warn", "NO_SSHD", "OpenSSH not installed", "pkg install openssh (bootstrap.sh --apply)");
  if (!inv.bins.sv) add("warn", "NO_RUNIT", "termux-services (runit) not installed", "pkg install termux-services (bootstrap.sh --apply)");
  return f;
}
