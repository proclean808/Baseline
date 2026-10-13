# Conventions

Mechanically enforced by `scripts/validate.mjs`. A violation fails `npm run validate`
(and therefore `npm run check`), so a turn cannot pass review with one wrong.

## Canonical product name

The product name is written exactly, character for character:

    PlatFormula.One

- `P` uppercase
- `latFormula` — lowercase except the `F`
- `.` literal dot
- `One` — uppercase `O`, lowercase `n`, lowercase `e`

Forbidden variants (any of these fails validation in tracked files):
`platformula`, `Platformula`, `platFormula`, `PlatFormula.ONE`, `PlatFormula.one`,
`platformula.one`, `Plat Formula`, `PlatFormula One`.

`scripts/validate.mjs` holds the canonical string in `CANONICAL_NAME` and the
forbidden set in `FORBIDDEN_NAME_RE`; it scans tracked text files and exits
non-zero on any forbidden occurrence.
