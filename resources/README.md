# Baseline Donor Harvest Registry

This plane inventories external projects and capabilities without making them canonical code.

Pipeline:

`DISCOVER -> INVENTORY -> NORMALIZE -> FINGERPRINT -> CLASSIFY -> MATCH -> SIFT -> REVIEW -> ADMIT`

An inventory record is evidence, not authority. A donor is never copied, vendored, executed, or merged merely because it scores highly.

## Storage policy

Git stores normalized metadata, provenance, hashes, classification, match assessments, and pointers. Bulk page bodies, binaries, archives, and cloned repositories stay outside Git unless separately admitted.

## Initial sources

Product Hunt, Y Combinator, Techstars, Kickstarter, StartEngine, ClawHub, Sourcegraph, and Sourcebot.

Source-specific acquisition rules live in `sources.yaml`. Collectors must respect source terms, robots directives, authentication requirements, licensing, and rate limits. A source marked `manual_review` is not crawled automatically.

## Classification

Every record receives a stable `donor_id` plus taxonomy coordinates. `matchups` records which Baseline project/capability was evaluated, the assessment timestamp, evidence, and score vector. This permits repeated rescanning without overwriting historical assessments.

## Local-first operation

Run `python scripts/harvest.py inventory` to initialize/check the local inventory. Network adapters are intentionally fail-closed: an adapter must be explicitly implemented and enabled before it can fetch a source.
