# Pinned KAGE phone install

Source: https://github.com/farmcan/kage
Commit: 729873ec59f39847fa0ea87e3c7b6fb8a312d423. License: MIT.

The shell installer reuses this repository's retained four-fixture date patch
and records build metadata from the actual pinned source commit. It installs
only the locked runtime dependency, with npm lifecycle scripts disabled, then
runs all upstream Node tests. It does not log in, start model agents, export
private transcripts, delete old sessions or install a boot service.

From this Baseline feature checkout on Termux:

```bash
bash tools/kage/install-local.sh
node "$HOME/.local/share/statestack/kage-729873ec/src/cli.js" serve --host 127.0.0.1 --port 9876 --read-only
```

Open http://127.0.0.1:9876 on that same phone. The S26 is already installed
and the local viewer is running. S25 is not connected and is untested.

Local CLI session stores are supported. ChatGPT mobile chat history and the
missing web-source drawer are not fetched by this app. Enabling dispatch,
real authenticated model resume, cross-device transport and Android boot
persistence are separate integration work. No boot/restart resilience claimed.
