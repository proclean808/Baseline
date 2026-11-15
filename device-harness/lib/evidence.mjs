// Hash-chained, redacted JSONL evidence for device-harness.
// Every action is recorded with an explicit state: REQUESTED -> EXECUTED -> VERIFIED (or FAILED / BLOCKED).
// Receipts are hash-linked (SHA-256 over canonical JSON). They are not signatures.
import { createHash, randomUUID } from "node:crypto";
import { appendFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname } from "node:path";
import { execFileSync } from "node:child_process";
import { hostname } from "node:os";

const SECRET_PATTERNS = [
  [/\b(gh[pousr]_[A-Za-z0-9]{20,})\b/g, "[REDACTED:github-token]"],
  [/\b(sk-[A-Za-z0-9_-]{20,})\b/g, "[REDACTED:api-key]"],
  [/\b(xox[abpr]-[A-Za-z0-9-]{10,})\b/g, "[REDACTED:slack-token]"],
  [/\b(AKIA[0-9A-Z]{16})\b/g, "[REDACTED:aws-key]"],
  [/(bearer\s+)[A-Za-z0-9._~+/=-]{16,}/gi, "$1[REDACTED:bearer]"],
  [/(password|passwd|secret|token|api[_-]?key)(\s*[=:]\s*)\S+/gi, "$1$2[REDACTED]"],
  [/-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----/g, "[REDACTED:private-key]"],
  [/\/data\/data\/com\.termux\/files\/home/g, "~"],
  [/\/data\/user\/0\/[\w.]+/g, "[app-private]"],
  [/\b(100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b/g, "[tailnet-ip]"],
  [/\b((?:\d{1,3}\.){3}\d{1,3})\b/g, "[ip]"],
];

/** Redact secrets, private paths and addresses from any string. */
export function redact(text) {
  let out = String(text ?? "");
  for (const [re, rep] of SECRET_PATTERNS) out = out.replace(re, rep);
  return out;
}

/** Deep-redact every string inside a JSON-able value. */
export function redactDeep(value) {
  if (typeof value === "string") return redact(value);
  if (Array.isArray(value)) return value.map(redactDeep);
  if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, redactDeep(v)]));
  return value;
}

export function canonical(value) {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(canonical).join(",")}]`;
  return `{${Object.keys(value).sort().filter((k) => value[k] !== undefined).map((k) => `${JSON.stringify(k)}:${canonical(value[k])}`).join(",")}}`;
}

const sha256 = (s) => createHash("sha256").update(s).digest("hex");

let harnessCommit;
export function harnessRevision() {
  if (harnessCommit !== undefined) return harnessCommit;
  try {
    harnessCommit = execFileSync("git", ["rev-parse", "HEAD"], { cwd: new URL("..", import.meta.url).pathname, stdio: ["ignore", "pipe", "ignore"] }).toString().trim();
  } catch {
    harnessCommit = process.env.FE_HARNESS_COMMIT ?? null;
  }
  return harnessCommit;
}

export class Ledger {
  constructor(path) {
    this.path = path;
  }

  all() {
    if (!existsSync(this.path)) return [];
    return readFileSync(this.path, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
  }

  lastHash() {
    const a = this.all();
    return a.length ? a[a.length - 1].receipt_hash : "genesis";
  }

  /**
   * @param {object} r { device, scenario, state, verdict?, command?, expected?, actual?, detail? }
   *   state: REQUESTED | EXECUTED | VERIFIED | FAILED | BLOCKED
   */
  record(r) {
    const base = redactDeep({
      schema_version: "1.0.0",
      receipt_id: randomUUID(),
      at: new Date().toISOString(),
      controller: { host: hostname(), agent: process.env.FE_AGENT ?? "unspecified", harness_commit: harnessRevision() },
      device: r.device ?? null,
      scenario: r.scenario,
      state: r.state,
      verdict: r.verdict ?? null,
      transport: r.transport ?? null,
      command: r.command ?? null,
      exit_code: r.exit_code ?? null,
      expected: r.expected ?? null,
      actual: r.actual ?? null,
      detail: r.detail ?? null,
      prior_receipt_hash: this.lastHash(),
    });
    const receipt = { ...base, receipt_hash: sha256(canonical(base)) };
    mkdirSync(dirname(this.path), { recursive: true });
    appendFileSync(this.path, JSON.stringify(receipt) + "\n");
    return receipt;
  }

  verifyChain() {
    const problems = [];
    let prior = "genesis";
    for (const [i, r] of this.all().entries()) {
      const { receipt_hash, ...rest } = r;
      if (r.prior_receipt_hash !== prior) problems.push(`receipt ${i} breaks chain`);
      if (sha256(canonical(rest)) !== receipt_hash) problems.push(`receipt ${i} hash mismatch`);
      prior = receipt_hash;
    }
    return problems;
  }
}
