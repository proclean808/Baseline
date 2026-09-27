# SpinDrift powered by EddyGPT

SpinDrift is the proposed orchestration and feedback loop layer above the two-phone TanDock transport. EddyGPT is its voice control plane, not a model SKU or a currently connected microphone.

The first implemented brake is `eddy_gpt_gate.py`. It reads a JSON candidate task, checks transcript binding and an exact anchor, a single target and capability, current Git HEAD and briefing bytes, and a bounded replay fingerprint. Exit 0 means `PROPOSAL_ONLY`; exit 2 means `BLOCKED`. Both mean `execution_authority: NONE`. An authenticated voice adapter and Lattice authorization are required before this becomes an execution path. A caller must maintain prior fingerprints outside the LLM; this script itself does not provide durable replay prevention, semantic intent validation, or a device lease.

Run local checks: `python3 -m unittest discover -s integrations/spindrift -p 'test_*.py' -v`.

Naming: SpinDrift = system/feedback layer; EddyGPT = voice command interface; TanDock = two-phone device link. Status: deterministic gate tested in a local Git fixture; no live voice or phone runtime verified. See [TanDock architecture](../tandock/README.md).
