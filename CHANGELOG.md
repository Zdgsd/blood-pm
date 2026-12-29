# Changelog

## v0 (2026-12-29)

First working prototype. The receipt format, the check/proof-status workflow, and
the mutation showcase all run against the real `blood` toolchain (0.0.23).

- `blood-pm check` — run `blood check` over a package, record a receipt in
  `.blood-pm/receipts/`.
- `blood-pm proof-status` — render the verdict table (`+` / `x` / `?`) from
  recorded receipts.
- `blood-pm mutate` — weaken each `needs`/`fails` annotation, re-check, report
  what the checker actually pins (CAUGHT vs SURVIVED).
- `blood-pm receipt` — print or validate a receipt (recomputes its canonical hash).
- Receipt format spec (RECEIPT.md): binds package, revision, checker identity,
  file hashes, verdict and diagnostics, with a canonical tamper-evident hash.
  Registry-independent: the same shape carries a Blood ownership verdict or a
  Rattle AnTT proof.
- Examples: `example/demo` (minimal package), `example/effect-demo` (needs/fails
  annotations, for the mutate showcase).
- Unit tests (10) + CI.

Not yet: the real CLI in Blood (`cli/blood-pm/`), registry consumption, publishing
CI, website, cross-checker receipts.