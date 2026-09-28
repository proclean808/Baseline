# SpinDrift powered by EddyGPT

**Design reference:** LangSmith's existing campaign uses “We catch your drift.” This is attribution, not a proposed original SpinDrift tagline. See https://www.langchain.com/ and https://docs.langchain.com/langsmith/online-evaluations-llm-as-judge .

The driving metaphor is a fast turn with the rear end sliding. SpinDrift observes the difference between intended trajectory and measured result, proposes a bounded correction, verifies whether that correction regained the target, and repeats within an explicit budget. A brake is reserved for stale signals, unsafe or unauthorized actions, repeated overshoot, or an unresolved side effect. No model gets to invent traction by merely claiming success. A gyroscope is an orientation/rate sensor or angular-momentum reference, while steering requires a control action; the software analogy is `setpoint -> observation -> error -> bounded correction -> verified response`. Curling illustrates a timed intervention that can alter travel or straighten the path. Planetary axial tilts are different and do not define a universal stability angle.

Spin also has distinct product meanings: **route** a task between S26 and S25, **reframe** a draft against observed evidence, or **stabilize** a feedback loop. A news-cycle reframing is labeled as interpretation, with sources attached; it never overwrites observed evidence.

SpinDrift is the proposed orchestration and feedback loop layer above the two-phone TanDock transport. EddyGPT is its voice control plane, not a model SKU or a currently connected microphone.

## Anti-Drift Gates

The gate report names transcript integrity, anchored intent, current state, device routing, and bounded loop checks. An invalid envelope blocks at the envelope gate. Every result reports execution authorization as `UNCONNECTED`; passing proposal checks does not execute a command. Future runtime gates must bind user/device identity, Lattice authorization, lease and idempotency, tool result, and postcondition evidence before any side effect.

The first implemented brake is `eddy_gpt_gate.py`. It reads a JSON candidate task, checks transcript binding and an exact anchor, a single target and capability, current Git HEAD and briefing bytes, and a bounded replay fingerprint. Exit 0 means `PROPOSAL_ONLY`; exit 2 means `BLOCKED`. A blocked request may include a deterministic `correction_hint` for the next proposal; it never silently alters or executes the task. Both mean `execution_authority: NONE`. An authenticated voice adapter and Lattice authorization are required before this becomes an execution path. A caller must maintain prior fingerprints outside the LLM; this script itself does not provide durable replay prevention, semantic intent validation, or a device lease.

Run local checks: `python3 -m unittest discover -s integrations/spindrift -p 'test_*.py' -v`.

Naming: SpinDrift = system/feedback layer; EddyGPT = voice command interface; TanDock = two-phone device link. [Orbital](../orbital/README.md) is a candidate governed API/data gateway on a Docker host; it is not the two-phone transport or an installed component. Status: deterministic gate tested in a local Git fixture; no live voice or phone runtime verified. See [TanDock architecture](../tandock/README.md).
