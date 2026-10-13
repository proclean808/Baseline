# Pair-Chain

Repo-as-bus handoff between two independent agent seats (e.g. a ChatGPT seat and a
Claude seat) and a phone-side worker seat. The agents never link to each other or
to a device: each appends hash-chained turn records to a shared chain in the repo
and reads the others'. The repo is the wire.

```
claude  TURN(propose) ─┐
                       ├─> worker TURN(receipt, executed) ─> chatgpt TURN(propose) ─> ...
chatgpt TURN(propose) ─┘
```

- Monotonic `seq`, hash-chained by `prev_sha256` == predecessor `body_sha256`.
- Only `seat=worker` may write an executed `receipt`; agent seats propose and read.
- No self-authorization: authority/verification stay in Logic Lattice and the
  Reactive Sentry. A `halt` turn ends the chain.
- No secrets in a turn body; no live inter-agent or device link.
