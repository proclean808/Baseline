# Sourcebot context tooling — 2026-10-11

Status: inspected upstream; NOT CONNECTED or deployed in this Work runtime.

User requested "Sourcebot/graph, call powerful tools" while Baseline continuation was active.
Exact public GitHub repository sourcebot/graph returned 404. The verified project is
<https://github.com/sourcebot-dev/sourcebot>. No Sourcebot or Sourcegraph tool was present in
the callable tool inventory. GitHub code search was invoked on canonical Baseline and upstream
Sourcebot; this was not a Sourcebot MCP invocation.

Official MCP documentation: <https://docs.sourcebot.dev/docs/features/mcp-server>.
It uses Streamable HTTP at /api/mcp, with OAuth or a user-scoped API key. Current documented
tools include grep, list_repos, read_file, list_tree and list_commits, plus symbol navigation.
Upstream changelog confirms the old search_code name was renamed to grep. Do not configure
a client using outdated tool names or infer private-repository indexing from the public demo.

Official setup requires Node, Docker and Docker Compose. Docker is absent in this Work shell.
No user's Sourcebot deployment URL, authorization or indexed Baseline instance was available.
No server, client configuration, account or repository-indexing settings were changed.

Proposed role in PlatFormula.One: source context across permitted Repo Nodes, upstream dependency
lookup, definitions/references and commit-pinned evidence inputs for Council hydration. This is
context acquisition; Council authority, model briefing delivery and executor recovery remain separate
gates. Require an authenticated list_repos call, Baseline ref lookup, read_file and a bounded grep
before marking an integration verified. Commit their real responses and index/ref freshness.
