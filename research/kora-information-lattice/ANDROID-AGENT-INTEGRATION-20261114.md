# KORA Android agent integration — verified 2026-11-14
S25 Shizuku Plus rish command returned uid=2000(shell). Service Keeper Android package com.shaunkleyn.service_keeper present; its monitoring rules and boot persistence NOT validated.
Source clones: ~/ModSquad/06-modules/agent-landscape-20261114/
- opencyclone (20 MB previous clone): Android app with helper shell process, hidden display, accessibility, human approval. No APK in source clone and no published GitHub latest release (404). Official instructions require Android SDK platform 36 and JDK17 to build; neither SDK path was found on S25. Not installed.
- OpenManus (2.6 MB): FoundationAgents/OpenManus, general agent framework, Python 3.12, uv/conda, browser-use MCP; source only, no runtime setup.
- MetaGPT (62 MB): FoundationAgents/MetaGPT, multi-agent framework; includes metagpt/ext/android_assistant for learn-by-demonstration / autonomous Android operations; source only, no runtime setup.
- Existing sources: kora, Droidance, OpenPhoneUse, OpenCyclone, awesome-android-agents.
Proposed integration: Shizuku shell privilege + OpenCyclone UI executor + MetaGPT Android demonstration/replay + OpenManus planner/browser tools + KORA evidence/authorization controller. Never combine privilege grants automatically.
NEXT: validate Service Keeper rule in UI, obtain supported Android SDK build host for OpenCyclone, build/sign/test APK, authorize on S25, capture evidence, replicate on S26. Preserve existing Desktop Commander connection and Shizuku pairing.
