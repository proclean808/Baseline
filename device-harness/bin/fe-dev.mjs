#!/usr/bin/env node
// fe-dev: independent controller CLI for the PlatFormula.One two-phone control plane (Baseline issue #18).
// Runs on any controller host with OpenSSH (laptop, CI runner with network access, the *other* phone).
//
//   fe-dev status                              per-device dashboard from the ledger
//   fe-dev doctor   <device>                   read-only inventory + lifecycle conflicts
//   fe-dev verify   <device> [--probes a,b]    capability probes (gate A, D, phantom killer)
//   fe-dev restart  <device> <service>         gate B: restart via an independent verified channel
//   fe-dev recover  <device>                   doctor, bring down services up via independent channel, verify
//   fe-dev crashtest <device> <service> --yes  gate E: SIGKILL + single-supervisor recovery
//   fe-dev soak     <device> [--minutes 60] [--interval 60]   gate C
//   fe-dev reboot   <device>                   reboot recovery (operator reboots the phone)
//   fe-dev cross    <from> <to>                device-to-device command path
//   fe-dev report   [--out file.md]            markdown dashboard + gate matrix from the ledger
//   fe-dev ledger-verify                       recheck the receipt hash chain
//
// Flags: --config <devices.json> --ledger <file.jsonl> --json --yes --allow-input --allow-reboot --agent <name>
// Exit: 0 PASS, 1 FAIL, 3 BLOCKED, 2 usage.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { Ledger } from "../lib/evidence.mjs";
import { makeTransport } from "../lib/transport.mjs";
import { verifyDevice, safeRestart, crashTest, soak, rebootRecovery, crossDevice, doctor, secondaryChannel } from "../lib/scenarios.mjs";
import { renderReport, deviceStatus } from "../lib/report.mjs";

const argv = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a.startsWith("--")) {
    const k = a.slice(2).replace(/-/g, "_");
    const next = argv[i + 1];
    if (next !== undefined && !next.startsWith("--") && !["json", "yes", "allow_input", "allow_reboot"].includes(k)) {
      flags[k] = next;
      i++;
    } else flags[k] = true;
  } else pos.push(a);
}
const [cmd, ...args] = pos;
if (flags.agent) process.env.FE_AGENT = flags.agent;

const configPath = resolve(flags.config ?? (existsSync("devices.json") ? "devices.json" : join(homedir(), ".config/fe-dev/devices.json")));
const ledgerPath = resolve(flags.ledger ?? join(homedir(), ".local/state/fe-dev/ledger.jsonl"));
const ledger = new Ledger(ledgerPath);

function loadConfig() {
  if (!existsSync(configPath)) throw new Error(`no device config at ${configPath} (copy devices.example.json)`);
  const cfg = JSON.parse(readFileSync(configPath, "utf8"));
  for (const [id, d] of Object.entries(cfg.devices ?? {})) {
    d.id = id;
    d.transports = (d.transports ?? []).map((t) => makeTransport(t, { timeout_s: cfg.timeout_s }));
  }
  return cfg;
}

function ctxFor(cfg) {
  return {
    ledger,
    flags: { allow_input: !!flags.allow_input, yes: !!flags.yes, allow_reboot: !!flags.allow_reboot },
    device(id) {
      const d = cfg.devices?.[id];
      if (!d) throw new Error(`unknown device ${id}; configured: ${Object.keys(cfg.devices ?? {}).join(", ")}`);
      return d;
    },
    say: (m) => !flags.json && console.error(m),
  };
}

const code = (v) => (v === "PASS" ? 0 : v === "BLOCKED" ? 3 : 1);
function emit(obj, line) {
  if (flags.json) console.log(JSON.stringify(obj, null, 2));
  else console.log(line ?? JSON.stringify(obj, null, 2));
}

async function main() {
  switch (cmd) {
    case "status": {
      const cfg = existsSync(configPath) ? JSON.parse(readFileSync(configPath, "utf8")) : { devices: {} };
      const rows = Object.keys(cfg.devices ?? {}).map((id) => deviceStatus(ledger.all(), id));
      emit(rows, rows.map((r) => `${r.device.padEnd(6)} last_ok=${r.last_verified_at ?? "never"} gateA=${r.gates.A ?? "-"} restarts=${r.restarts} crashtests=${r.crashtests} last_failure=${r.last_failure ?? "-"}`).join("\n") || "no devices configured");
      return 0;
    }
    case "doctor": {
      const r = await doctor(ctxFor(loadConfig()), args[0]);
      emit(r, `${r.verdict} doctor ${args[0]}\n` + (r.findings ?? []).map((f) => `  [${f.severity}] ${f.code}: ${f.msg}\n          -> ${f.action}`).join("\n"));
      return code(r.verdict);
    }
    case "verify": {
      const probes = flags.probes ? String(flags.probes).split(",") : undefined;
      const r = await verifyDevice(ctxFor(loadConfig()), args[0], { probes });
      emit(r, `gate A ${r.gate_A}  ${args[0]} model=${r.identity?.model ?? "?"} android=${r.identity?.release ?? "?"}\n` + r.results.map((x) => `  ${x.verdict.padEnd(7)} ${x.transport.padEnd(22)} ${x.probe.padEnd(15)} ${x.detail ?? ""}`).join("\n"));
      return code(r.gate_A);
    }
    case "restart": {
      const r = await safeRestart(ctxFor(loadConfig()), args[0], args[1], { pattern: flags.pattern });
      emit(r, `${r.verdict} restart ${args[1]} on ${args[0]}${r.via ? ` via ${r.via}` : ""} ${r.detail ?? ""}`);
      return code(r.verdict);
    }
    case "recover": {
      const ctx = ctxFor(loadConfig());
      const d = await doctor(ctx, args[0]);
      const down = (d.inventory?.services ?? []).filter((s) => !/^run:/.test(s.status) && !s.down_file);
      const actions = [];
      for (const s of down) {
        const t = await secondaryChannel(ctx, args[0], s.name);
        if (!t) {
          actions.push({ service: s.name, verdict: "BLOCKED", detail: "no independent channel" });
          continue;
        }
        const res = await t.exec(`sv up "$PREFIX/var/service/${s.name.replace(/[^\w.-]/g, "")}" 2>&1; sleep 3; sv status "$PREFIX/var/service/${s.name.replace(/[^\w.-]/g, "")}" | head -1`);
        const ok = /^run:/m.test(res.stdout);
        ctx.ledger.record({ device: args[0], scenario: `recover:${s.name}`, state: ok ? "VERIFIED" : "FAILED", verdict: ok ? "PASS" : "FAIL", transport: t.id, command: `sv up ${s.name}`, actual: res.stdout.trim().slice(0, 200) });
        actions.push({ service: s.name, verdict: ok ? "PASS" : "FAIL", via: t.id });
      }
      const v = await verifyDevice(ctx, args[0], { probes: ["identity", "shell", "supervision"] });
      const verdict = actions.some((a) => a.verdict === "FAIL") ? "FAIL" : v.gate_A;
      emit({ verdict, doctor: d.findings, actions, verify: v.gate_A }, `${verdict} recover ${args[0]}: ${actions.length} service(s) acted on; gate A ${v.gate_A}`);
      return code(verdict);
    }
    case "crashtest": {
      const r = await crashTest(ctxFor(loadConfig()), args[0], args[1], { pattern: flags.pattern });
      emit(r, `${r.verdict} crashtest ${args[1]} on ${args[0]} recovered_ms=${r.recovered_ms ?? "-"} instances ${r.instances_before ?? "?"}->${r.instances_after ?? "?"} ${r.detail ?? ""}`);
      return code(r.verdict);
    }
    case "soak": {
      const r = await soak(ctxFor(loadConfig()), args[0], { minutes: Number(flags.minutes ?? 60), intervalS: Number(flags.interval ?? 60), maxOutageS: Number(flags.max_outage ?? 300) });
      emit(r, `${r.verdict} soak ${args[0]} ${r.up ?? 0}/${r.heartbeats ?? 0} up, longest outage ${r.longest_outage_s ?? "-"}s ${r.detail ?? ""}`);
      return code(r.verdict);
    }
    case "reboot": {
      const r = await rebootRecovery(ctxFor(loadConfig()), args[0], { timeoutS: Number(flags.timeout ?? 900) });
      emit(r, `${r.verdict} reboot ${args[0]} recovered_ms=${r.recovered_ms ?? "-"} ${r.detail ?? r.supervision?.detail ?? ""}`);
      return code(r.verdict);
    }
    case "cross": {
      const r = await crossDevice(ctxFor(loadConfig()), args[0], args[1]);
      emit(r, `${r.verdict} ${args[0]} -> ${args[1]} model=${r.model ?? "-"} ${r.detail ?? ""}`);
      return code(r.verdict);
    }
    case "report": {
      const cfg = existsSync(configPath) ? JSON.parse(readFileSync(configPath, "utf8")) : { devices: {} };
      const md = renderReport(ledger.all(), Object.keys(cfg.devices ?? {}), ledger.verifyChain());
      if (flags.out) writeFileSync(resolve(flags.out), md);
      emit({ markdown: md }, md);
      return 0;
    }
    case "ledger-verify": {
      const p = ledger.verifyChain();
      emit({ ok: p.length === 0, problems: p, receipts: ledger.all().length }, p.length ? p.join("\n") : `chain intact (${ledger.all().length} receipts) ${ledgerPath}`);
      return p.length ? 1 : 0;
    }
    default:
      console.error(readFileSync(new URL(import.meta.url), "utf8").split("\n").filter((l) => l.startsWith("//")).slice(0, 17).map((l) => l.slice(3)).join("\n"));
      return cmd ? 2 : 0;
  }
}

main().then((c) => process.exit(c), (e) => {
  console.error(`fe-dev: ${e.message}`);
  process.exit(2);
});
