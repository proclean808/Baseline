# TERMUKU / KORA zero-liner installer concept
Captured 2026-11-14. STATUS: PROPOSED, NOT DEPLOYED.

Goal: zero user-entered terminal commands for authorized app installation, configuration and proof on S25/S26.
Contract: REQUESTED -> PREFLIGHT -> AWAITING_AUTHORIZATION -> AUTHORIZED -> EXECUTING -> VERIFYING -> VERIFIED / FAILED / BLOCKED.
Inputs: vetted release URL, pinned version and digest, target device, desired monitoring profile, authorization grant.
Execution adapters: Termux package tools, Android package installer, Shizuku/rish when approved and functional; avoid unauthorized silent install.
Verification: Android package ID/version, service state, log receipt, per-device evidence and rollback metadata.
Safety: no replacement of working Shizuku fork without explicit approval; no credential logging; avoid duplicate supervisors; honor Android permission prompts.
Candidates for evaluation: adv-install; shizuku-termux; InstallWithOptions. No candidate integration verified.
Dependencies: device-local authorization, package source integrity, transport health, independent verifier.
Dual-device rollout: S25 installed Service Keeper; S26 pending connection.
