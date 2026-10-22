# Google AI Mode — shared-medium search graph experiment

Date: 2026-10-22. Original user request: "Open up Google and let's see you deliver me a search graph that we do together" and "go into the AI part and use Gemini in there"; "I can have fifty windows open"; "Trap this. Capture this."

Hypothesis: Google Search AI Mode can serve as a user-visible shared research surface for agent-mediated query fan-out, follow-ups, source capture, and evidence graph generation. This is not proof of direct access to a Gemini API or fifty concurrent controllable sessions.

Verified: S26 Ultra Android control opened https://www.google.com/ai in Chrome. Foreground ChromeTabbedActivity confirmed. Accessibility hierarchy included AI Mode, PRO, AI Mode history, New thread, and a signed-in greeting. Search not yet submitted in this experiment.

Proposed seed: Can authorized Android agents coordinate multiple AI application interfaces, capture results, and build a shared searchable research graph?

Branches: Android control; Google AI Mode and Gemini; shared memory; secure device transport. Acceptance: submit query; read back exact query; record source URLs and output; construct provenance-linked graph; replay from a fresh session. No private data uploaded without consent.
