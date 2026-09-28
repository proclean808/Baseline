# BaseNine MCP server and ModelPlexer boundary

Status: the stdio MCP server exists on this draft branch and passes a local wire test. No physical phone MCP client, LiteLLM proxy, provider auth, or live model route is connected.

**BaseNine** is the MCP-facing name for the Baseline monorepo. Launch from a real Git checkout with `python3 integrations/basenine/server.py` as an MCP stdio command. It implements the 2025-11-25 initialize/initialized lifecycle, `tools/list`, `tools/call`, and `ping` with newline-delimited JSON-RPC. It advertises two tools:

- `basenine.hydrate(agent)` calls the existing fail-closed `scripts/agent-entry.py`, including Git fast-forward and bounded briefing. It returns only `execution_authority: NONE`. An unavailable Git remote blocks hydration.
- `basenine.model_routes()` currently returns `UNCONNECTED` and a candidate provider list. It makes **no** model API call.

Run `python3 -m unittest discover -s integrations/basenine -p 'test_*.py' -v` for the wire handshake, tool call, blocked entry, and uninitialized-request tests. This small stdlib transport implementation is not a full MCP SDK or conformance certification. Stdio relies on the local launching client's filesystem and process trust; no public HTTP listener is exposed.

## ModelPlexer

The upstream [distribute-dev/modelplexer](https://github.com/distribute-dev/modelplexer) repository is archived and labels MCP/A2A plugins **planned**, so adopting it as a working MCP multiplexer would misrepresent its state. [LiteLLM's MCP Gateway](https://docs.litellm.ai/docs/mcp) already documents provider-agnostic model routing plus MCP server aggregation and permission scoping. Its [stdio configuration](https://docs.litellm.ai/docs/mcp_config_reference) can launch this BaseNine process from an absolute path on a Linux gateway host. Model credentials and authorization remain in that host's protected config, never in the Baseline Git tree. Do not set MCP tool calls to auto-execute across Lattice authority boundaries.

Topology: phone CLI/voice clients -> BaseNine hydration and council state -> model gateway route -> bounded proposal -> Lattice authorization -> device worker -> evidence. BaseNine and LiteLLM are **not deployed together yet**.

Primary protocol references: https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle ; https://modelcontextprotocol.io/specification/2025-11-25/basic/transports ; https://modelcontextprotocol.io/specification/2025-11-25/server/tools .
