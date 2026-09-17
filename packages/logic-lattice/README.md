# Logic Lattice

Governed execution boundary for Orbital Baseline.

`REACHABLE != AUTHORIZED != EXECUTED != ACCEPTED`

A proposer cannot self-authorize. An executor cannot self-verify. A verifier cannot canonicalize.

## HITL Routing

Human attention is a scarce control resource, not a blanket gate. Logic Lattice routes proposed actions according to calibrated uncertainty and consequence while keeping mandatory policy constraints outside the economic/risk calculation.

Conceptual routing score:

```text
routing_risk =
  P(error | calibrated evidence)
  × consequence
  × severity
  × irreversibility
```

The score is an input to authorization, never authorization by itself.

### Routing bands

| Band | Default route | Meaning |
|---|---|---|
| LOW | AUTO + VERIFY | Deterministic policy permits execution; consequence and calibrated error risk are below the autonomous threshold. |
| INTERMEDIATE | COUNCIL / VERIFIER | Re-evaluate, gather evidence, compare independent proposals, retry safely, or request human judgment when uncertainty remains material. |
| HIGH | HUMAN APPROVAL | Consequential or materially irreversible operation requires explicit human authorization before execution. |
| PROHIBITED | BLOCK | Policy, capability, identity, freshness, delegation, or hard-risk invariant fails. No score can override this band. |

Mandatory approval rules remain mandatory regardless of score.

## Authorization predicate

Illustrative contract:

```text
admissible =
  identity_valid
  && delegation_valid
  && capability_valid
  && policy_allows
  && freshness_valid
  && preconditions_valid

authorized =
  admissible
  && (
       routing_band == LOW
       || council_resolved == true
       || required_human_approval_received == true
     )
```

Production implementation must distinguish policy facts from model estimates.

## Confidence calibration

Do not trust a model's self-reported confidence as the probability of correctness.

Calibration must come from observed outcomes segmented by operation class, adapter, model/runtime, environment and material risk factors. Until enough evidence exists, confidence is UNKNOWN and routing fails toward additional verification or approval rather than optimistic autonomy.

Minimum evidence record:

```text
proposal_id
operation_class
proposer
runtime
capability
estimated_confidence
calibrated_error_probability
consequence
severity
irreversibility
policy_requirements
routing_band
authorization
execution_receipt
verification_result
postcondition
timestamp
```

## BlackWing integration

BlackWing's APPROVALS surface consumes Logic Lattice decisions. It must not become a queue containing every action.

- LOW: execute under an applicable grant, then verify.
- INTERMEDIATE: show active verification/council work; escalate only when required.
- HIGH: render a concise approval card containing action, target, reason, consequence, reversibility, evidence and exact requested grant.
- PROHIBITED: render the failed invariant and remediation path; never offer an approval button that can bypass policy.

The human should be able to understand the requested decision without reading raw agent reasoning.

## AlphaDroid / BetaDroid

**AlphaDroid Admission** decides whether the proposal is admissible and determines its routing requirements.

**BetaDroid Commit** refuses canonical mutation until the authorized execution is bound to evidence and its required postconditions are verified.

```text
PROPOSE
→ ALPHADROID ADMISSION
→ HITL ROUTER
→ AUTHORIZE / ESCALATE / BLOCK
→ EXECUTE
→ VERIFY
→ BETADROID COMMIT
→ EVIDENCE RECEIPT
```

## Fail-closed invariants

- MODEL SESSION != WORK THREAD != EXECUTION CONTEXT != CANONICAL STATE
- OBSERVED != PROPOSED != AUTHORIZED != EXECUTED != VERIFIED != COMMITTED
- FABRIC MEMBERSHIP != REACHABILITY != AUTHORITY != MUTATION
- MCP CONNECTIVITY != AUTHORIZATION
- UNKNOWN confidence != LOW risk
- UI success state != verified postcondition
- REVIEW COST never overrides a mandatory policy gate

## Acceptance

The HITL router is not complete until tests demonstrate:

1. prohibited operations cannot be authorized by a favorable score;
2. unknown/stale evidence cannot enter LOW;
3. low-risk operations can complete without unnecessary human review;
4. intermediate operations can gather additional evidence and be re-routed;
5. high-risk operations stop before execution pending an explicit scoped grant;
6. approval is bound to the exact operation parameters that were reviewed;
7. changed parameters invalidate prior authorization;
8. executor output alone cannot satisfy verification;
9. every terminal state emits an evidence receipt.
