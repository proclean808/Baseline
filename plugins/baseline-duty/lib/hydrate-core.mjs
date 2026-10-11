import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const REQUIRED = [
  'README.md',
  'AGENTS.md',
  '.council/duty-policy.json',
  'protocols/COUNCIL_ENTRY_EXIT.md',
  'evidence/ledger/README.md',
  'knowledge/donors/council-subscription-cli-bridges-2026-09-30.md',
  'knowledge/recovery/2026-09-30-recovered-intelligence-register.md'
];

function digest(text) {
  return crypto.createHash('sha256').update(text).digest('hex');
}

function findRoot(start) {
  let current = path.resolve(start);
  while (true) {
    if (fs.existsSync(path.join(current, '.council/duty-policy.json')) &&
        fs.existsSync(path.join(current, 'AGENTS.md'))) return current;
    const parent = path.dirname(current);
    if (parent === current) return null;
    current = parent;
  }
}

function git(root, args) {
  try {
    return execFileSync('git', ['-C', root, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return null;
  }
}

function newestDatedFile(dir, extension) {
  if (!fs.existsSync(dir)) return null;
  const candidates = [];
  function walk(current, depth) {
    if (depth > 4) return;
    for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
      const full = path.join(current, entry.name);
      if (entry.isDirectory()) walk(full, depth + 1);
      else if (entry.isFile() && /^\d{4}-\d{2}-\d{2}\./.test(entry.name) && entry.name.endsWith(extension)) candidates.push(full);
    }
  }
  walk(dir, 0);
  return candidates.sort().at(-1) || null;
}

function newestServiceSummary(root) {
  const dir = path.join(root, 'knowledge/operations');
  if (!fs.existsSync(dir)) return null;
  const names = fs.readdirSync(dir).filter((name) => /^service-summary-\d{4}-\d{2}-\d{2}\.md$/.test(name)).sort();
  return names.length ? path.join(dir, names.at(-1)) : null;
}

function readOptional(root, relative) {
  try { return fs.readFileSync(path.join(root, relative), 'utf8'); } catch { return ''; }
}

function excerpt(text, max) {
  const value = text.trim();
  return value.length > max ? value.slice(0, max) + '\n[excerpt clipped; open the source file for full context]' : value;
}

function tail(text, max) {
  const value = text.trim();
  return value.length > max ? '[earlier source text clipped]\n' + value.slice(-max) : value;
}

function section(text, title) {
  const start = text.indexOf(title);
  if (start < 0) return '';
  const next = text.indexOf('\n## ', start + title.length);
  return text.slice(start, next < 0 ? undefined : next);
}

function hydrateCore(options = {}) {
  const root = findRoot(options.cwd || process.cwd());
  const actor = options.actor || process.env.BASELINE_ACTOR_ID || 'unspecified-agent';
  const role = options.role || process.env.BASELINE_ROLE || 'Council worker';
  const runtime = options.runtime || process.env.BASELINE_RUNTIME || 'unspecified-runtime';
  const retained = options.retained || 'Prior thread/session memory is not admitted unless listed in granted_sources.';
  const toolList = options.tools || [];
  const failures = [];
  if (!root) {
    return { ok: false, root: null, failures: ['Not inside a Baseline checkout: .council/duty-policy.json and AGENTS.md were not found.'], receipt: null, brief: '' };
  }

  const files = [];
  for (const relative of REQUIRED) {
    const full = path.join(root, relative);
    if (!fs.existsSync(full) || !fs.statSync(full).isFile()) failures.push('Missing required source: ' + relative);
    else {
      const content = fs.readFileSync(full);
      files.push({ path: relative, sha256: digest(content), bytes: content.length });
    }
  }

  let policy = null;
  try { policy = JSON.parse(readOptional(root, '.council/duty-policy.json')); }
  catch { failures.push('Invalid JSON: .council/duty-policy.json'); }
  if (policy && policy.entry_state !== 'AUTHORIZED_STATELESSNESS') failures.push('Duty policy entry_state is not AUTHORIZED_STATELESSNESS.');
  if (policy && policy.exit_state !== 'ACCOUNTED_EGRESS') failures.push('Duty policy exit_state is not ACCOUNTED_EGRESS.');

  const ledgerPath = newestDatedFile(path.join(root, 'evidence/ledger'), '.md');
  const eventsPath = newestDatedFile(path.join(root, 'evidence/ledger/events'), '.jsonl');
  if (!ledgerPath) failures.push('No dated Evidence Ledger journal found.');
  if (!eventsPath) failures.push('No dated machine-readable Evidence Ledger event stream found.');

  const ledger = ledgerPath ? fs.readFileSync(ledgerPath, 'utf8') : '';
  const events = eventsPath ? fs.readFileSync(eventsPath, 'utf8').split(/\r?\n/).filter(Boolean) : [];
  const serviceSummaryPath = newestServiceSummary(root);
  if (!serviceSummaryPath) failures.push('No dated session service summary found in knowledge/operations.');
  const serviceSummary = serviceSummaryPath ? fs.readFileSync(serviceSummaryPath, 'utf8') : '';
  if (serviceSummaryPath) {
    const content = fs.readFileSync(serviceSummaryPath);
    files.push({ path: path.relative(root, serviceSummaryPath), sha256: digest(content), bytes: content.length });
  }
  let lastEvent = null;
  if (events.length) {
    try { lastEvent = JSON.parse(events.at(-1)); }
    catch { failures.push('Latest Evidence Ledger event is not valid JSON.'); }
  } else failures.push('Evidence Ledger event stream is empty.');
  if (lastEvent && (!lastEvent.event_id || !lastEvent.timestamp_utc || !lastEvent.result)) failures.push('Latest Evidence Ledger event is missing required receipt fields.');

  const top = git(root, ['rev-parse', '--show-toplevel']);
  const commit = git(root, ['rev-parse', 'HEAD']);
  const branch = git(root, ['branch', '--show-current']);
  const status = git(root, ['status', '--porcelain']);
  if (!top || path.resolve(top) !== path.resolve(root)) failures.push('Git root does not match the Baseline root.');
  if (!commit) failures.push('Baseline Git HEAD could not be read.');

  for (const relative of [ledgerPath, eventsPath]) {
    if (relative && !files.some((x) => x.path === path.relative(root, relative))) {
      const content = fs.readFileSync(relative);
      files.push({ path: path.relative(root, relative), sha256: digest(content), bytes: content.length });
    }
  }
  const timestamp = new Date().toISOString();
  const sourceSet = REQUIRED.concat([ledgerPath, eventsPath, serviceSummaryPath].filter(Boolean));
  const receipt = {
    receipt_type: 'baseline_hydration',
    receipt_version: 1,
    status: failures.length ? 'BLOCKED' : 'PASS',
    timestamp_utc: timestamp,
    actor_id: actor,
    role,
    runtime,
    repository: 'proclean808/Baseline',
    root,
    branch: branch || 'detached',
    commit_sha: commit,
    working_tree: status ? 'dirty' : 'clean',
    retained_state_assumptions: retained,
    available_tools: toolList,
    granted_sources: sourceSet.map((x) => path.isAbsolute(x) ? path.relative(root, x) : x),
    source_files: files,
    latest_event_id: lastEvent?.event_id || null,
    latest_event_result: lastEvent?.result || null,
    failures
  };

  const readme = readOptional(root, 'README.md');
  const instructions = readOptional(root, 'AGENTS.md');
  const donor = readOptional(root, 'knowledge/donors/council-subscription-cli-bridges-2026-09-30.md');
  const recovery = readOptional(root, 'knowledge/recovery/2026-09-30-recovered-intelligence-register.md');
  const recoveryHydration = section(recovery, '## Hydration');
  const brief = [
    'BASELINE COUNCIL ENTRY: ' + receipt.status,
    'Repo: proclean808/Baseline | branch: ' + receipt.branch + ' | commit: ' + (receipt.commit_sha || 'UNKNOWN'),
    'Working tree: ' + receipt.working_tree + ' | actor: ' + actor + ' | role: ' + role + ' | runtime: ' + runtime,
    'Retained state: ' + retained,
    'Entry policy: AUTHORIZED_STATELESSNESS. Access is not authority; this receipt grants no mutation rights.',
    'Required phases: OBSERVE -> PROPOSE -> AUTHORIZE -> EXECUTE -> VERIFY -> CANONICALIZE.',
    'Latest daily ledger: ' + (ledgerPath ? path.relative(root, ledgerPath) : 'MISSING'),
    'Latest event: ' + (lastEvent ? [lastEvent.event_id, lastEvent.timestamp_utc, lastEvent.result, lastEvent.action].filter(Boolean).join(' | ') : 'MISSING'),
    'Hydration file digests: ' + files.map((x) => x.path + '=' + x.sha256.slice(0, 16)).join('; '),
    failures.length ? 'HYDRATION BLOCKERS: ' + failures.join(' | ') : 'Hydration checks passed. Read the bounded state below before acting.',
    '',
    'BASELINE README',
    excerpt(readme, 500),
    '',
    'AGENT DUTY INSTRUCTIONS',
    excerpt(instructions, 2200),
    '',
    'LATEST LEDGER STATE',
    excerpt(ledger, 1200),
    '',
    'CURRENT COUNCIL DONOR STATE',
    tail(donor, 700),
    '',
    'RECOVERY REGISTER: HYDRATION SECTION',
    excerpt(recoveryHydration, 800),
    '',
    'LATEST SESSION SERVICE SUMMARY: ' + (serviceSummaryPath ? path.relative(root, serviceSummaryPath) : 'MISSING'),
    excerpt(serviceSummary, 8000),
    '',
    'If this receipt is BLOCKED, stop execution. For consequential work, append ENTRY and EXIT evidence. Never convert BLOCKED or UNKNOWN into PASS.'
  ].join('\n');

  return { ok: failures.length === 0, root, failures, receipt, brief };
}

export { hydrateCore };

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const args = Object.fromEntries(process.argv.slice(2).filter((x) => x.startsWith('--')).map((x) => {
    const pair = x.slice(2).split('=');
    return [pair[0], pair.slice(1).join('=') || true];
  }));
  const result = hydrateCore({
    cwd: args.cwd === true ? process.cwd() : (args.cwd || process.cwd()),
    actor: args.actor === true ? undefined : args.actor,
    role: args.role === true ? undefined : args.role,
    runtime: args.runtime === true ? undefined : args.runtime,
    retained: args.retained === true ? undefined : args.retained,
    tools: args.tools ? String(args.tools).split(',').filter(Boolean) : []
  });
  if (args.format === 'brief') process.stdout.write(result.brief + '\n');
  else if (args.format === 'json') process.stdout.write(JSON.stringify(result.receipt || { status: 'BLOCKED', failures: result.failures }, null, 2) + '\n');
  else if (args.format === 'codex') {
    const output = { hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: result.brief } };
    if (!result.ok) { output.continue = false; output.stopReason = 'Baseline hydration failed closed.'; }
    process.stdout.write(JSON.stringify(output) + '\n');
  } else process.stdout.write(JSON.stringify(result.receipt || { status: 'BLOCKED', failures: result.failures }) + '\n');
  if (!result.ok) process.exitCode = 2;
}
