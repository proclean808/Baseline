# Orbital data gateway candidate for SpinDrift

Status: upstream documentation and Linux Compose reviewed; **not installed or running**. The current workspace has no Docker executable. S26 shell connector is offline. Orbital is an API/data integration gateway, not the phone agent runtime or the Grok CLI.

Official quick start: https://orbitalhq.com/docs/ ; launch script: https://start.orbitalhq.com/start.sh . It expects Docker + Compose on macOS, Linux, or Windows, downloads a host-specific Compose file, then starts services and checks `http://localhost:9022/api/actuator/health`. It will ask for a sign-in/license on first open. On a Linux host that actually has Docker, the vendor's interactive development command is `curl -sSL https://start.orbitalhq.com/start.sh | bash`; review the script before executing.

Review of `https://start.orbitalhq.com/docker-compose.yml?os=linux` on 2026-09-27: Orbital defaults to image tag `next`; Postgres uses `postgres:15` with example password `changeme`; Nebula defaults to `next` and mounts the Docker daemon socket; ports 9022, 25432, 8099, 9090 are mapped. The launcher calls `docker compose pull`, so an unattended rerun may advance the images. This vendor setup is a local demo, not a pinned Baseline deployment. For a controlled host install, pin each image digest, replace example credentials, disable Nebula and its Docker socket unless its tests are needed, and bind services according to the intended access path.

Integration position: Orbital can catalog and govern external APIs/data sources behind the SpinDrift orchestrator. Lattice still authorizes device actions and trade actions, and Hermes/Grok remain separate runtimes. No API connection to Baseline has been configured.

Acceptance: a host with Docker runs a reviewed pinned Compose stack, `docker compose ps` shows healthy services, `curl -fsS http://localhost:9022/api/actuator/health` returns healthy, and a real source query produces an observable trace without granting downstream execution. Evidence remains pending.
