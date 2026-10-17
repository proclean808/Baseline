# Assist Gate

Fail-closed AI-to-human assistance handoff state machine.

Trusted session identity is supplied out-of-band. Requested/active human assistance closes model
input/output, excludes helper media from inference, and only reopens after an authoritative terminal
event with a fresh listener generation.

This package does not grant authority or initiate external calls by itself.
