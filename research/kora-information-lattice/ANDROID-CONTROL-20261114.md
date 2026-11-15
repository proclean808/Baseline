# Android control and service recovery
Captured 2026-11-14. Device S25 SM-S938U1. S26 not remotely reachable at capture time.

OBSERVED: S25 has Termux, Termux:Boot, Termux:API, Shizuku (moe.shizuku.privileged.api), Shizuku Plus (af.shizuku.plus.api), MacroDroid, Desktop Commander.
VERIFIED: after reboot, ~/.termux/boot/00-kora-bootstrap invoked 2026-11-14 22:21:12 PST; dc-watchdog and kora-health started; Desktop Commander reconnected.
VERIFIED: Service Keeper package com.shaunkleyn.service_keeper installed on S25; release v1.0.5 ARM64; APK at ~/storage/downloads/Service-Keeper-v1.0.5-arm64.apk. SHA256 of initial downloaded APK: e6802c63cb71037c0d562c491d4ca0796afc443942ae3f4bebf8431187a1a37d.
OBSERVED: local adb devices empty after reboot; no confirmed post-reboot ADB pairing.
OBSERVED: two Desktop Commander remote agents after manual launch, watchdog checks only process presence. Requires single-instance coordination.
NOT VERIFIED: Service Keeper Shizuku permission, monitoring targets, boot restoration, S26 installation.
BLOCKED: rish shell privilege test not completed; direct execution returned Permission denied, shell retry was asynchronous.
PROPOSED: Service Keeper monitors selected Android background/accessibility/notification services; do not duplicate Termux watchdog ownership.
Source: https://github.com/sklndev/Service-Keeper
Source: https://github.com/kdanina/Shizuku-WirelessDebug
Source: https://github.com/zacharee/InstallWithOptions
Source: https://github.com/austinsager/adv-install
No screen lock code or authentication secret is stored here.
