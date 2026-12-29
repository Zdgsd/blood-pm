# Receipt format

A receipt binds a checker result to the package revision it judged, so "this
package is checked" is evidence, not a manifest claim. The format is a JSON
record with a canonical hash over its sorted-key serialization, which makes a
receipt tamper-evident: change any field and the `receipt` hash no longer
recomputes.

The format is registry-independent. The same shape carries a Blood ownership
verdict (`checker.identity: "blood-check"`) or a Rattle AnTT proof
(`checker.identity: "antt"`); only the identity changes. That is the point: one
receipt format, many checkers.

## Record

```json
{
  "package": {
    "name": "effect_demo",
    "version": "0.1.0"
  },
  "revision": "35edd6fd...",
  "checker": {
    "identity": "blood-check",
    "version": "0.0.23"
  },
  "files": [
    { "path": "lib.blood", "hash": "a1b2c3d4e5f6a7b8" },
    { "path": "package.blood", "hash": "..." }
  ],
  "verdict": "pass",
  "diagnostics": "...",
  "receipt": "9f86d081884c7d65"
}
```

| Field | Meaning |
|---|---|
| `package.name` / `package.version` | the package this receipt judges, read from `package.blood` |
| `revision` | `git rev-parse HEAD` if in a git repo, else the canonical package-tree hash (sha256 over sorted `*.blood` paths + contents, first 16 hex chars) |
| `checker.identity` | what ran the check: `blood-check` (Blood ownership/typecheck) or `antt` (Rattle prover). Registry-independent. |
| `checker.version` | the checker's version string |
| `files` | every `*.blood` file judged, with its content hash. A receipt is bound to the exact file set, so a stale receipt is detectable. |
| `verdict` | `pass` / `fail` / `incomplete` |
| `diagnostics` | the checker's output (empty on a clean pass) |
| `receipt` | sha256 over the canonical serialization of the record above (sorted keys, compact separators, first 16 hex chars). Tamper-evident. |

## Canonical hash

The `receipt` field is computed over the record *without* the `receipt` field
itself, serialized as `json.dumps(record, sort_keys=True,
separators=(",", ":"))` and sha256'd, first 16 hex chars. `blood-pm receipt`
recomputes it and reports OK or MISMATCH, so a hand-edited or truncated receipt
fails validation.

## Why a hash and not a signature

v0 receipts are records of *that run*, not signed attestations. The hash makes a
receipt tamper-evident within a registry, not authoritatively signed. Signing
(a detached signature over the canonical record) is a natural v1 addition once a
registry consumes receipts; the format leaves room for it without changing the
core record.

## Relationship to rattle-pm's receipt

rattle-pm (the Rattle side) has the same shape, with `checker.identity: "antt"`
and the checker running the AnTT prover over spec twins. The open design task
[rattle-pm#4](https://github.com/Zdgsd/rattle-pm/issues/4) is the registry-facing
receipt format; this spec is the Blood-side instance of it. If thorn adopts a
receipt layer (thorn#24), this format is the proposal.