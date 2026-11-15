// Per-device dashboard and gate matrix rendered from the ledger. Only receipts count; plans do not.
const GATE_OF = (scenario) => {
  if (scenario === "verify") return "A";
  if (scenario.startsWith("restart:")) return "B";
  if (scenario === "soak") return "C";
  if (["probe:screen_observe", "probe:input"].includes(scenario)) return "D";
  if (scenario.startsWith("crashtest:")) return "E";
  if (scenario === "reboot") return "C-reboot";
  if (scenario.startsWith("cross:")) return "cross";
  return null;
};

export function deviceStatus(receipts, device) {
  const mine = receipts.filter((r) => r.device === device);
  const final = mine.filter((r) => r.verdict);
  const gates = {};
  for (const r of final) {
    const g = GATE_OF(r.scenario);
    if (g) gates[g] = r.verdict; // latest wins
  }
  const verified = mine.filter((r) => r.state === "VERIFIED");
  const fails = final.filter((r) => r.verdict === "FAIL");
  const caps = {};
  for (const r of final.filter((x) => x.scenario.startsWith("probe:"))) caps[r.scenario.slice(6)] = { verdict: r.verdict, at: r.at, via: r.transport };
  return {
    device,
    last_verified_at: verified.at(-1)?.at ?? null,
    last_heartbeat_at: mine.filter((r) => r.scenario === "soak:heartbeat" && r.verdict === "PASS").at(-1)?.at ?? null,
    gates,
    capabilities: caps,
    restarts: final.filter((r) => r.scenario.startsWith("restart:") || r.scenario.startsWith("recover:")).length,
    crashtests: final.filter((r) => r.scenario.startsWith("crashtest:")).length,
    last_failure: fails.at(-1) ? `${fails.at(-1).scenario} @ ${fails.at(-1).at}: ${fails.at(-1).detail ?? ""}`.slice(0, 200) : null,
  };
}

const GATES = [
  ["A", "Authenticated external command"],
  ["B", "Restart without losing the only channel"],
  ["C", ">=60 min locked/backgrounded soak"],
  ["C-reboot", "Reboot recovery"],
  ["D", "UI: screen observation and input (separately)"],
  ["E", "Crash -> single-supervisor recovery, no duplicates"],
  ["cross", "Device-to-device command path"],
];

export function renderReport(receipts, devices, chainProblems = []) {
  const st = devices.map((d) => deviceStatus(receipts, d));
  const cell = (v) => v ?? "NOT RUN";
  const lines = [
    "# Two-phone control plane: acceptance report",
    "",
    `Generated ${new Date().toISOString()} from ${receipts.length} receipts. Ledger chain: ${chainProblems.length ? "BROKEN (" + chainProblems.join("; ") + ")" : "intact"}.`,
    "",
    "Only receipts count. NOT RUN means no receipt exists, not that the capability works.",
    "",
    `| Gate | Meaning | ${devices.join(" | ")} |`,
    `|---|---|${devices.map(() => "---").join("|")}|`,
    ...GATES.map(([g, m]) => `| ${g} | ${m} | ${st.map((s) => cell(s.gates[g])).join(" | ")} |`),
    "",
  ];
  for (const s of st) {
    lines.push(`## ${s.device}`, "", `- Last verified: ${s.last_verified_at ?? "never"}`, `- Last soak heartbeat: ${s.last_heartbeat_at ?? "never"}`, `- Restarts/recoveries: ${s.restarts} · crash tests: ${s.crashtests}`, `- Last failure: ${s.last_failure ?? "none"}`, "");
    const caps = Object.entries(s.capabilities);
    if (caps.length) {
      lines.push("| Capability | Verdict | Via | At |", "|---|---|---|---|", ...caps.map(([k, v]) => `| ${k} | ${v.verdict} | ${v.via ?? ""} | ${v.at} |`), "");
    }
  }
  const all = st.flatMap((s) => GATES.map(([g]) => s.gates[g]));
  const overall = devices.length && all.every((v) => v === "PASS") ? "SHIP" : all.some((v) => v === "PASS") ? "PARTIAL" : "BLOCKED";
  lines.push(`**Overall: ${overall}**`, "");
  return lines.join("\n");
}
