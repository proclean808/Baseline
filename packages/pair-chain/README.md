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

## Three checks, never conflated

1. **Integrity** — records unmodified and contiguous (hash chain + seq).
2. **Authorship** — a receipt was *actually* written by the worker, proven by an
   Ed25519 signature over the turn against a trusted worker key. The `seat` field
   alone is not authorship. `verify(records, { trustedKeys })` enforces it; with no
   keys it returns `authenticated: false` (integrity only).
3. **Execution** — that the action *happened*. The chain never proves this; it
   needs execution evidence checked by Logic Lattice / the Reactive Sentry.

## On-disk layout (so a second seat can format a turn)

A chain lives on a branch under:

```
pair-chain/<chain_id>/<seq padded to 4>.turn.json
```

Each file is one turn record: `{turn_id, chain_id, seq, seat, kind, parent, body,
body_sha256, prev_sha256, ts, key_id, sig}`. `body_sha256 = sha256(canonical(body))`
(top-level keys sorted); `prev_sha256` = the predecessor's `body_sha256` (empty-
string sha256 for seq 0). A `receipt` turn (seat `worker` only) is signed; the
signature covers `{chain_id, seq, seat, kind, parent, body_sha256, prev_sha256, ts}`.
A writer reads the whole directory, runs `PairChain.verify`, then writes the next
contiguous `seq`. Two writers at the same `seq` is a fork — re-read and advance.
