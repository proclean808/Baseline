import { hydrateCore } from '../lib/hydrate-core.mjs';

const result = hydrateCore({
  cwd: process.cwd(),
  actor: 'codex-session',
  role: 'Baseline worker; propose unless explicitly granted execution authority',
  runtime: 'Codex SessionStart hook',
  tools: ['Codex CLI tools (runtime-verified separately)', 'Ask LLM MCP (connection health only)']
});
const output = {
  hookSpecificOutput: {
    hookEventName: 'SessionStart',
    additionalContext: result.brief
  }
};
if (!result.ok) {
  output.continue = false;
  output.stopReason = 'Baseline hydration failed closed: ' + result.failures.join('; ');
}
process.stdout.write(JSON.stringify(output) + '\n');
