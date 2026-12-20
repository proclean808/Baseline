# PF1 discovery source map

Updated 2026-12-19. Search surfaces discover leads; each candidate must be checked against its own source, revision, license and runtime evidence. The entries below are providers or catalogs, not claims that PF1 has deployed them.

## Code and repository search

- GitHub repository search: https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories — project-level metadata and discovery. CLI supports `gh search repos`.
- GitHub code search: https://docs.github.com/en/search-github/github-code-search/about-github-code-search — code-level results; API and UI syntax differ.
- Sourcegraph: https://sourcegraph.com/docs/code-search — cross-repository search over available indexed repositories.
- Sourcebot: https://github.com/sourcebot-dev/sourcebot — self-hosted code search and MCP; requires configured repositories and access. Already in PF1 donor registry.
- Zoekt: https://github.com/sourcegraph/zoekt — underlying code indexing/search engine, not a universal repository discovery service. User account includes a repository named zoekt; deployment status unverified.
- Searchcode: https://searchcode.com/ — analyze/search a specified public repository; self-hosting product availability differs.
- oss-search: https://github.com/sblattj/oss-search — MIT; combines local index and optional live GitHub, grep.app, Sourcegraph, deps.dev, ecosyste.ms, npms.io. Default mode is an offline stub, so do not describe demo results as live. No Android binary is listed; building on Termux is unverified.
- Ecosyste.ms: https://ecosyste.ms/ — repository/package and dependency ecosystem metadata; useful for related projects and maintainers.
- Libraries.io: https://libraries.io/ — package metadata and dependent/discovery trails.

## Agent, skill, MCP and community sources

- Installed S25 Hermes: `hermes skills search QUERY --source all --limit 8 --json`. Actual results and supported transports must be checked; command can take time. Code index: `~/.hermes/hermes-agent/scripts/build_skills_index.py`. It covers several registries, but the generator itself is not a deployed fresh index.
- ClawHub: https://github.com/openclaw/clawhub — OpenClaw skill/plugin registry.
- skills.sh and CLI: https://github.com/vercel-labs/skills — skill directory and finder.
- Official MCP Registry: https://registry.modelcontextprotocol.io/ — metadata for MCP servers, not a security attestation.
- Claude official and community marketplaces: https://github.com/anthropics/claude-plugins-official and https://github.com/anthropics/claude-plugins-community.
- Universal Skill Finder: https://github.com/bibryam/universal-skill-finder — MIT; searches multiple skill registries and reports source coverage. It is a candidate, not an installed PF1 integration.
- SerpentStack: https://github.com/Benja-Pauls/SerpentStack — skill and MCP directory aggregation; check source and license before use.
- skilldb: https://github.com/AmazingAng/skilldb — combined skills index; underlying records and license need validation.
- Hugging Face Hub, GitHub topics/awesome lists, Hacker News, Product Hunt and Reddit — discovery leads. Trace a claim to original sources and check provenance/terms.

## Recovered strategies

1. Hydrate through existing Baseline `node scripts/context-entry.mjs` before new work; read the current registry and live source artifacts. This only loads context; it is not an authorization or a freshness guarantee.
2. Exact-name and close-variant collision search with context: entity, geography, category, owner and date. A zero-hit result is not trademark clearance.
3. Search problem-to-workflow, not only a product category; seek complete lifecycle replacements as well as smaller reusable components.
4. Follow repository links, owners, forks, dependencies, package indexes, lists and integrations; keep distinct same-name entities separate.
5. Compare features, access, license and costs; differentiate vendor claims, code inspection and independently tested results. Never promote a score or star count into proof.
6. File every lead and source with date, bucket and next action; preserve conflicting findings. Do not install, contact or send data as a side effect of discovery.

## Limits

The local SQLite filing tool is a prototype supporting source-backed records, candidate graph links and an optional GitHub repository search adapter. It does not automatically search all sources listed above, classify legal rights, sync devices, verify truth, or run continuously. Existing Baseline and Hermes remain independent; no production integration is claimed.
