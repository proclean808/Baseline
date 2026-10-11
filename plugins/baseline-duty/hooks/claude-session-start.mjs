import { hydrateCore } from '../lib/hydrate-core.mjs';

const result = hydrateCore({
  cwd: process.cwd(),
  actor: 'claude-code-session',
  role: 'Independent reviewer; propose unless explicitly granted execution authority',
  runtime: 'Claude Code SessionStart hook',
  tools: ['Claude Code tools (runtime-verified separately)', 'Ask LLM MCP (connection health only)']
});
const output = {
  continue: result.ok,
  stopReason: result.ok ? undefined : 'Baseline hydration failed closed: ' + result.failures.join('; '),
  hookSpecificOutput: {
    hookEventName: 'SessionStart',
    additionalContext: result.brief
  }
};
process.stdout.write(JSON.stringify(output) + '\n');
