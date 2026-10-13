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

## Integrity scope and limitations

Bodies use recursive, lexically sorted object keys and ordered arrays. Only finite
JSON primitives, dense arrays and plain objects are accepted; cycles, undefined,
symbols, functions, accessors and hidden properties fail closed. Nested content is
hashed and checked for secret-looking prefixes. Stored and returned bodies are
defensive copies. Replay validates record shape, one chain ID, known seats/kinds,
unique turn IDs, backward parent references, contiguous sequence and halt finality.

The secret-prefix heuristic is not comprehensive credential detection: arbitrary
secrets can lack recognizable prefixes. Keep raw exports, credentials and sensitive
account data outside this repository.

The v1 digest covers **body only**. Metadata such as valid seat labels and timestamps
is structurally checked but is not included in the body hash. A SHA-256 chain is not
a signature: it cannot authenticate the writer, prove a `worker` identity, confer
an execution grant, or detect wholesale rewriting without a trusted external
anchor. Canonical admission and execution still require Logic Lattice / Sentry
authorization and independent evidence. This package launches no polling daemon
and no actual agents. Previously nested bodies generated with the broken serializer
require migration into a new chain; their old hashes do not validate under the repair.
