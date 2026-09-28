# TapHistory · Mobile Command Droid

TapHistory is the append-only command receipt log for the mobile voice/tap
assistant. Each record ties command text to its capture method, phone, and
intended agent so the operator can inspect what was heard or tapped and what
happened next.

## Current implementation

The Baseline CLI stores one JSON receipt per command under
`state/tap-history/`. Audio bytes and credentials are not stored in these
records. New entries always begin as `CAPTURED_NOT_EXECUTED` with
`execution_authority: NONE`. Capturing a command does not invoke a model, issue a
phone action, or authorize a trade.

From the Baseline checkout:

```sh
python3 scripts/tap-history.py capture \
  --source voice --device S26 --agent grok \
  --command-text "Check the S25 bridge status"

python3 scripts/tap-history.py list --device S26 --limit 20
```

Supported sources are `voice`, `tap`, and `share`. The initial adapter boundary
is plain text, so an Android speech recognizer or accessibility UI must pass
recognized text into `capture`; this CLI does not claim to provide a native
Android app or background microphone service. Execution and status updates
remain separate, gated operations.

## Verify

```sh
python3 -m unittest discover -s tests -p 'test_tap_history.py' -v
```
