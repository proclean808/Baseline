# Duo bridge in Baseline

This package lives in `proclean808/Baseline`. It records paired phone `hello`
receipts under `state/inbox/` as **observed, unverified evidence**. Pair secrets,
node-local state, logs, and process IDs stay under ignored `.local/duo/`.
Only `publish` commits receipt files. It does not write canonical state.

## On each phone

Clone the **Baseline** repository into `~/Baseline` with your existing Git
credentials; do not paste a token into chat or a script. Run in Termux on each phone:

```bash
if [ ! -d "$HOME/Baseline/.git" ]; then git clone https://github.com/proclean808/Baseline.git "$HOME/Baseline"; fi
cd "$HOME/Baseline"
git switch main
git pull --ff-only
python3 packages/duo-bridge/duo.py init S26
python3 packages/duo-bridge/duo.py pair
python3 packages/duo-bridge/duo.py start
```

On the second phone, replace `S26` with `S25` and run `pair 'CODE_FROM_S26'`
instead of bare `pair`. The first phone prints the pair code locally. Do not
commit or send it to a model. `start` prints candidate IP addresses. Use a
reachable Wi-Fi/hotspot/USB-tether IP, not an MTP file-transfer connection.

## Prove and publish

On S26, pass the S25 IP; on S25, pass the S26 IP:

```bash
cd ~/Baseline
python3 packages/duo-bridge/duo.py hello OTHER_PHONE_IP
python3 packages/duo-bridge/duo.py status
python3 packages/duo-bridge/duo.py publish
```

`CROSS_NODE_HELLO_PASS` requires two different node IDs and an authenticated
response. Repeat the `hello` and `publish` on the other phone. A push can fail
if Git credentials or branch sync are missing; the local receipt remains in
`state/inbox/`. Pull before retrying if the remote advanced.

## Load context into a new CLI model session

```bash
cd ~/Baseline
python3 scripts/agent-entry.py --agent codex
```

Use `claude`, `grok`, `gemini`, or the registered CLI adapter ID in place of
`codex`. The command pulls the repo, reads the bounded briefing and that
agent's mailbox, and returns `ENTRY_BLOCKED` if Git or context loading fails.

The `brief` output is bounded state for an agent adapter to supply at session
startup. It cannot automatically inject context into an existing ChatGPT,
Claude, Grok, or Gemini conversation. A model/session integration must invoke
`brief` and pass its output, then account for its own actions under the Council
Entry and Exit Protocol. Receipt publication is evidence sharing, not a signed
canonical patch.

## Agent-to-agent mailbox

Each CLI agent must fetch the same Baseline branch before receiving and publish
its own message or acknowledgment afterward. Messages are typed proposals;
reading them never authorizes execution.

```bash
cd ~/Baseline
python3 scripts/agent-bus.py send --from-agent codex --to-agent grok --kind Choice --value 'inspect-peer-receipt'
python3 packages/duo-bridge/duo.py publish
```

In the Grok CLI worktree, run `git pull --ff-only`, then:

```bash
python3 scripts/agent-bus.py inbox --agent grok
python3 scripts/agent-bus.py ack --agent grok --id MESSAGE_ID_FROM_INBOX
python3 packages/duo-bridge/duo.py publish
```

Valid kinds: `Choice` (1–500 text characters), `Score` (number 0–1), `Null`
(empty). The IDs and payloads are in `state/messages/`; read receipts are in
`state/acks/`. This is an actual repo mailbox between CLI processes. It does
not bridge hosted chat sessions until their launchers run these commands.

## Email wake intake (receiver required)

A mail receiver must deliver the complete RFC822 message to stdin of
`python3 scripts/wake-task.py --approved-sender jonbehr808@gmail.com --verified-sender AUTHENTICATED_SENDER`. The receiver must determine `AUTHENTICATED_SENDER` from trusted mailbox authentication, not from the email header.
The script accepts only that exact sender and `[BASELINE WAKE]` subject prefix,
rejects oversized or empty instructions, deduplicates `Message-ID`, and writes
`state/tasks/<id>.json` with `QUEUED_UNAUTHORIZED`. Run `duo.py publish` to
share that queued task through Git. An authorized worker must explicitly claim
and run the task under the Council Entry Protocol; an email is never an
execution grant.

The receiver is **not active** in this branch. The ChatGPT Gmail event trigger
could not be created because the account already has its five available tasks;
the connected Make team has no Gmail, GitHub, or AI Agent connection. Do not
claim always-on email wake until a receiver is connected and a real email
creates a task in Baseline.

## Assigned work and visual trace

`python3 scripts/agent-entry.py --agent codex` returns the registered role, current task, skill list, knowledge paths, briefing, targeted inbox, and up to 20 previous events for that agent. Other registered IDs are `claude`, `gemini`, and `grok`. The assignment is bounded task context, not a hidden conversation memory or an execution grant.

```bash
python3 scripts/agent-trace.py record --agent codex --task shared-state --phase VERIFY --summary "Two checkout handoff passed" --evidence state/acks/RECEIPT.json
python3 scripts/agent-trace.py board
python3 packages/duo-bridge/duo.py publish
```

Open `state/trace-board.html` in a browser for status cards and an event timeline. Trace events are append-only JSON under `state/trace/`, self-reported, and tied to the checkout HEAD; cite actual receipts for verification. Regenerate the board after pulling fresh events. Unregistered agents stop at the entry gate until an explicit bounded assignment is added.
