# OpenManus donor review — 2026-10-13

**Decision:** qualify OpenManus as a planning/tool/MCP donor for an isolated host runtime. Do not copy its desktop installer into native S26 Termux. Preserve the existing private archive, phone handoff and voice entry points while evaluating a narrow adapter.

Repository: [FoundationAgents/OpenManus](https://github.com/FoundationAgents/OpenManus). Pin: [`3309bf4e416fb1c74b008f3e86494439a31bad53`](https://github.com/FoundationAgents/OpenManus/tree/3309bf4e416fb1c74b008f3e86494439a31bad53), resolved from `git ls-remote ... HEAD` on October 13, 2026. Repository license metadata identifies MIT; `setup.py` declares package version `0.1.0`. That package field is not a release/compatibility guarantee.

This is a **bounded source review**: sixteen selected files retrieved from a 145-file, nontruncated repository tree, approximately 11% by file count. Key methods/defaults were inspected, and fourteen retrieved Python files passed AST parsing without importing or executing the framework. No dependencies, browser, provider account or inference runtime was installed; no task was run. This is not a complete repository teardown or runtime acceptance test.

## What the inspected source implements

| Area | Actual source evidence | Relevance / limit |
|---|---|---|
| General agent | `app/agent/manus.py` supplies Python execution, file editing, ask-human and terminate tools, plus configurable MCP clients. Manus defaults to `max_steps=20`. `main.py` accepts a typed terminal prompt and calls the agent. | Useful tool-loop foundation. No automatic knowledge of either phone, private account or customer site. |
| Planning / multiple agents | `run_flow.py` constructs Manus and optionally DataAnalysis. It calls a planning flow with a one-hour outer timeout. `PlanningFlow` selects an executor for the current step and awaits that agent before selecting another step. | Agent selection and sequential task decomposition exist. The reviewed path is not a five-worker parallel Council implementation. The README explicitly calls this multi-agent entry point unstable. |
| Completion semantics | `_execute_step()` marks a plan step completed after `agent.run()` returns. The base run loop can return a max-step-termination string. | A returned string/completed marker is not independent proof that requested work succeeded. Preserve the project's external evidence/verification gate. |
| Browser | Manus defaults to starting `uvx browser-use --cli-mcp`, unless configured/disabled; source adds browser MCP tools and server instructions. Browser Use local mode targets Chrome/Chromium; remote selection can use explicit CDP/name settings and its cloud account. Requirements also include BrowserGym/Playwright. | Desktop/host browser automation donor, not native Android UI control. The `uvx browser-use` invocation is unpinned at this commit and needs a qualified version before a reproducible deployment. |
| MCP | Client code supports stdio and SSE; standalone `app/mcp/server.py` exposes bash, editor and terminate tools over its stdio entry point. | Reusable integration boundary, with potentially powerful actions. It is not an authenticated connection to every paid model/app. |
| LLM routing | `app/llm.py` constructs OpenAI-compatible, Azure or AWS/Bedrock clients from configuration and tracks token counts/optional limits. The tree contains an Ollama example configuration. | API/endpoint configuration exists; local endpoint compatibility must be tested. ChatGPT Pro/Claude Pro app logins are not automatically reused by this API adapter. |
| Memory / serialization | `Memory` is an in-process list capped at 100 messages, with `to_dict_list()` for structured serialization. | Useful data structure, not a durable cross-phone archive, thread collector, import watcher or automatic hydration protocol. |
| Logs / visible evidence | `app/logger.py` writes stderr and DEBUG-level files under the project `logs/` directory; tool-call/server code logs assistant-visible content, arguments and outputs. | Source of execution evidence after suitable privacy controls. Such logs do not expose a provider's hidden chain of thought. Tool arguments/results can be sensitive; keep them private and avoid automatic publication. |
| Voice | Reviewed CLI/agent entry points accept text and no STT→LLM→TTS path was found in those entry points. | The existing `agentctl voice` remains the phone voice adapter. Wiring it to OpenManus would be a separate bounded backend adapter, not an existing upstream feature proven here. |
| Execution isolation | `PythonExecute` uses a child process with a timeout but passes normal Python builtins into `exec`. `SandboxSettings.use_sandbox` defaults to false. | The child/timeout is not an OS permission sandbox. Run any retained execution tools inside a separate, scoped host sandbox before admission to the control plane. |

The legacy `BrowserSettings` class also defaults `disable_security=True`; its relationship to the active browser path must be checked when selecting a browser tool. Do not adopt that setting as a production default. This observation does not establish that the separate Browser Use MCP child applies that legacy setting.

## Android / installation qualification

The README creates a Python **3.12** environment; `setup.py` permits `>=3.12`. The S26 previously reported Python **3.14.6**. Meeting a broad minimum does not establish dependency compatibility.

The inspected `requirements.txt` includes `pydantic_core~=2.27.2`, `playwright~=1.51.0`, `browsergym~=0.13.3`, `datasets~=3.4.1`, Pillow `<11`, tiktoken, Docker SDK and other native/desktop dependencies. `setup.py` and `requirements.txt` have different dependency sets/ranges, so installing the package and installing the full requirements are not equivalent qualification paths.

Official PyPI metadata checked for the referenced baseline versions:

| Package | Observed distribution evidence | S26 implication |
|---|---|---|
| [pydantic-core 2.27.2](https://pypi.org/pypi/pydantic-core/2.27.2/json) | 100 distributions; no Android-tagged wheel and no `cp314` wheel; source archive exists. | The requested phone environment would need separate build/runtime qualification; standard desktop wheels do not establish native Android support. |
| [Playwright 1.51.0](https://pypi.org/pypi/playwright/1.51.0/json) | Seven wheels targeting desktop macOS, Windows and manylinux; no Android-tagged wheel or source archive in that version's release metadata. | The upstream full-requirements install has a concrete native-Termux packaging gap. Do not force-install a manylinux wheel as an Android wheel. |

The generic Astral installer in the README was already observed failing for `aarch64-linux-android` in the owner's desktop-script attempt. The phone's subsequently installed native Termux `uv` resolves that installer bootstrap problem; it does **not** resolve Python, wheel or browser compatibility. Do not run automatic Python/browser downloads on the phone as a substitute for qualification.

A standard Linux host/container with the intended Python version is the next candidate runtime. No host build or inference test was conducted here, so it remains a candidate rather than a shipped backend. Docker is a listed SDK dependency; an operational Docker daemon is needed only for a selected Docker isolation path, not proven as a requirement for every agent mode.

## Fit with the current project

Keep one narrow boundary: a reviewed task manifest enters the existing private operator; a separately authorized, isolated host worker runs a selected OpenManus flow; structured results, file hashes and execution metadata return to the private archive. Phone Syncthing handoff and `agentctl voice` can remain separate adapters. Require explicit worker identity, task scope, allowed tools, duration/token budget and output location before enabling any execution-capable donor tool.

Use the planning/status model as a donor candidate first. Do not replace durable sessions/ThreadLocker storage with the in-process Memory object, infer success from plan markers, silently launch the default unpinned browser, or add a new hosted service/language simply because the repository has an integration example.

**Hosted Manus Space is separate.** The root operator's anonymous check around October 13, 20:34 UTC observed `https://platformula.one` returning HTTP 200 with a frameset source of `https://platformula-one.manus.space`. That routing observation does not establish customer-chat functionality or access to the site's administrative account. OpenManus source does not automatically administer Manus Space, migrate its data or unlock its paid account.

**Related names:** MetaGPT is a separate role/SOP framework identified by the root's primary README review; its different runtime constraints still need qualification. GemGPT currently resolves to at least two distinct candidate projects in the root's research, so no intended donor is selected. OpenOpen.ai remains unresolved/parked-domain evidence rather than a verified software integration. Details and owner branding proposals are retained in [the concept register](concept-register-20261013.md).

## Retrieval / input provenance

All repository inputs below were retrieved at the exact pin above, rather than an unversioned installer URL. The review used the README, dependency/configuration files and selected agent/flow/tool modules, plus the two official PyPI JSON metadata pages. Source code was parsed only; no credentials were supplied or actual tools executed.

| Retrieved path | SHA-256 of retrieved UTF-8 content |
|---|---|
| README.md | `47782e69584033d58236b5447fc61fd054170374d0c46ccdb863dad417423b57` |
| requirements.txt | `826c5232877dd1d462fbea3e2935d4566a2a2be55e1bdd34a7d869f68211f641` |
| setup.py | `e8999f54fbb007035ccdf8caef5f4aba48431673e1b5485a5a028699dfb76cce` |
| run_flow.py | `e1a7cb4c03c61c614412e29d56eed414905ab617254f24ad3746fa6d70b750db` |
| main.py | `0fc32dc40cac0148ecb5c0e78be46cbf64e681133e3cad5e8dadd1fafad69fdf` |
| app/agent/manus.py | `8ad579bf731d1d14408eb00b95450a5f075580e89d77ee009e78de58d1aef0c1` |
| app/flow/planning.py | `d5a81791dca87ae567334fedcd128e8d1639aad5c56a7c661470cdb9c7925c00` |
| app/config.py | `c6a4e0fb26cb0a32e501f8c7ae8c63ebf73a031c7d010fd3aeb4dbc9983d7e02` |
| app/schema.py | `d0e508d54d237d6ee307cf0aaaf523aa8d3c3a4bf7daffe3d336e292c5fdfb91` |
| app/agent/base.py | `d47eb88a4ed0487b2c2933e9a7bbaa6159ea395c81a263ff0410f179d7340aa8` |
| app/agent/toolcall.py | `01d514133932e8d525eacc7d2bad043f21f109474ff5f69a00aeb3e6a4513adf` |
| app/llm.py | `c9fd72396fccd8e27d3e205527dabef0e29a2643b05c93cd2b459da864c27052` |
| app/tool/python_execute.py | `c6bf31db1c1226b1a63c764046e255cfab7a16944a60b4e2ab7db0387d623861` |
| app/logger.py | `94367153205fa2cea2512cda9a0bd0b56f3499a50361faa86fdee59cedd2c11b` |
| app/mcp/server.py | `1bff8be30814e7707202c416b2a812614d97a5ad065fb926aa1f65c554dbb2f4` |
| app/tool/mcp.py | `114520652d4ec3d4aa9ec691d87d29eec1d61b1ac4b62e5eb1e27767075c4f47` |

## Accounted egress

Produced this review and updated the concept register. Retained public source excerpts/metadata in the research runtime, with the pinned input hashes above. No OpenManus or native browser installation, provider/model call, phone permission change, enrollment, external message or purchase. No raw user account export or credentials copied. Outstanding: isolated-host dependency resolution, real task acceptance, restricted-tool adapter design and target-device/customer validation. No canonical authorization or SignedReceipt is issued by this review.
