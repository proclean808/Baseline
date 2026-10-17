# Synchronization Governor

## Purpose

The Synchronization Governor is the pacing and phase-control module for multi-agent operation. It prevents concurrency from outrunning context integrity, authorization, verification capacity, or evidence accounting.

It is not a scheduler, model router, or authorization system. It consumes their state and decides whether the system may admit another agent, increase concurrency, hold, downshift, or return to neutral.

## Mechanical analogy

- **Gear** = allowed concurrency and mutation envelope.
- **Camshaft** = phase ordering and timing constraints.
- **Carburation / mixture** = ratio of execution throughput to verification/evidence capacity.
- **Compression** = bounded context and synchronized state before work is released.
- **Governor** = prevents requested speed from exceeding the safe operating envelope.
- **Downshift** = reduce concurrency before faults compound.
- **Neutral** = stop new execution while preserving trace/evidence accounting.

## States

| Gear | Active agents | Mutation | Intended use |
|---|---:|---|---|
| NEUTRAL | 0 | No | halt / resync / fault containment |
| FIRST | 1 | No | single-agent inspection and calibration |
| SECOND | <=3 | No | council alignment, challenge, planning |
| THIRD | <=6 | Yes, separately granted | coordinated bounded execution |
| FOURTH | <=12 | Yes, separately granted | scaled execution after proven headroom |

Gear never grants authority. It only defines the maximum operating envelope. Every mutation still requires a valid grant.

## Preflight envelope

Every joining agent MUST independently pass:

1. Council admission complete.
2. Current grant valid for the requested capability.
3. Capability declared.
4. Context within configured budget.
5. Latency inside current envelope.
6. Queue pressure inside current envelope.
7. Verification capacity available.

A standby agent does not inherit the authority, context, credentials, or execution state of an active agent.

## Upshift rule

An upshift is admitted only when:

- all active agents report synchronized state;
- backpressure is clear; and
- verification headroom is positive.

Requested speed is advisory. The governor decides admissible speed.

## Downshift rule

Any of these conditions causes an automatic one-gear downshift:

- queue pressure;
- latency breach;
- verification lag;
- stale context;
- agent desynchronization;
- error-rate breach.

Repeated unresolved faults eventually reach `NEUTRAL`.

## Phase lock

Work is released in bounded epochs:

`ADMIT -> ALIGN -> RELEASE -> EXECUTE -> TRACE -> VERIFY -> ACCOUNT -> ADVANCE`

An epoch does not advance while required acknowledgements are missing. Faster agents wait at the barrier; slower agents do not force other agents to speculate ahead.

## Backpressure

Execution capacity must never exceed verification/evidence capacity for sustained operation.

Define:

- `E` = execution work admitted per epoch;
- `V` = verification work that can be closed per epoch;
- `Q` = unverified queue depth;
- `Qmax` = configured queue ceiling.

Safe sustained operation requires `E <= V` and `Q < Qmax`.

Short bursts with `E > V` are permitted only while explicit verification headroom exists and the queue remains below `Qmax`; otherwise the governor downshifts.

## Non-negotiable invariants

- SPEED != AUTHORITY.
- CONCURRENCY != CONSENSUS.
- STANDBY != REPLICA OF AUTHORITY.
- EXECUTED != VERIFIED.
- VERIFIED != CANONICAL.
- DOWNSHIFT MUST NOT DISCARD TRACE OR EVIDENCE.
- GOVERNOR MAY REDUCE SPEED; IT MAY NOT EXPAND A GRANT.

## Runtime boundary

The governor may pause, admit, reject, or pace work. It may not override platform safety controls, system/developer instructions, credentials, authorization policy, or external service limits. `AUTHORIZED_STATELESSNESS` is a project context-admission rule, not a mechanism for suppressing higher-level controls.
