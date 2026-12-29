# blood-pm

A receipt layer for Blood. v0 prototype.

[![tests](https://github.com/Zdgsd/blood-pm/actions/workflows/tests.yml/badge.svg)](https://github.com/Zdgsd/blood-pm/actions/workflows/tests.yml)

Blood already has two package managers: [`blood pkg`](https://blood-lang.org) built
into the compiler, and [thorn](https://github.com/anomalyco/thorn), a registry,
lockfile and sandboxed build system written in Blood itself. What neither has is a
way to ask, after a build, *what was proved about this package at this revision*.
That is the gap blood-pm fills.

`blood check` reuses earlier results and `blood test` skips unchanged tests, which
is a speed story. A receipt is a different artifact: a record that binds a checker
result to (a) the exact package revision, (b) the spec files it judged, and (c) the
checker identity that judged it. Without that binding, "this package is checked" is
a manifest claim, not evidence. Two packages with the same name and different
revisions can share a stale receipt, and nothing notices.

blood-pm is the proposal filed as [anomalyco/thorn#24](https://github.com/anomalyco/thorn/issues/24),
with a working reference implementation. The sibling Rattle package manager
([Zdgsd/rattle-pm](https://github.com/Zdgsd/rattle-pm)) ships the same shape for
the AnTT prover; this is the Blood side.

## Tools

| Tool | Job |
|---|---|
| `blood-pm` | receipt layer: bind a checker result to the package revision it judged |
| `blood-pm check [PKG]` | run `blood check` over a package, record a receipt in `.blood-pm/receipts/` |
| `blood-pm proof-status [PKG]` | render the verdict table (`+` / `x` / `?`) from recorded receipts |
| `blood-pm mutate [PKG]` | weaken each `needs`/`fails` annotation, re-check, report what the checker actually pins |
| `blood-pm receipt [FILE]` | print or validate a receipt (recomputes its canonical hash) |

## What is working

The receipt format, the check/proof-status workflow, and the mutation showcase all
run against the real `blood` toolchain (0.0.23):

```
$ blood-pm check example/effect-demo
[OK] effect_demo 0.1.0 @ 35edd6fd -> pass
    receipt: .blood-pm/receipts/effect_demo-0.1.0-35edd6fd.json

$ blood-pm proof-status example/effect-demo
PACKAGE                  REV        CHECKER                VERDICT
----------------------------------------------------------------------
effect_demo 0.1.0        35edd6fd   blood-check 0.0.23    + pass

$ blood-pm mutate example/effect-demo
baseline: pass  |  2 effect annotation(s) to weaken

  SURVIVED  drop needs { std.sys.Stdio }
  CAUGHT    drop fails { TooBig }

1 caught, 1 survived
survivors are the promises the checker does NOT pin: decorative, not load-bearing
```

The `needs { std.sys.Stdio }` survivor is the point: the body never touches Stdio,
so the promise is decorative and the checker does not pin it. The `fails { TooBig }`
is load-bearing and the checker catches its removal. That is the question a receipt
answers for a registry: which guarantees in this package are real, and which are
comments.

## What is missing

- **The real CLI.** This prototype is Python >= 3.11 and validates the receipt
  format and workflow first. The real CLI will live in the compiler
  (`cli/blood-pm/`, written in Blood), the way thorn is written in Blood.
- **Registry consumption.** A registry that consumes portable proof evidence needs
  receipts, not `checked = true` flags. The format here is registry-independent;
  wiring it into a thorn registry snapshot is the next step.
- **Publishing CI and a website.** Not done.
- **Cross-checker receipts.** v0 records `blood-check` verdicts only. AnTT-style
  proof receipts (the rattle-pm shape) are the same format with a different
  `checker.identity`; generalizing the reader is straightforward.

## Receipt format

See [RECEIPT.md](RECEIPT.md). The short version: a JSON record binding `package`,
`revision`, `checker`, `files`, `verdict` and `diagnostics`, with a canonical
`receipt` hash over the sorted-key serialization so a receipt is tamper-evident.
The format is registry-independent: the same shape carries a Blood ownership
verdict or a Rattle AnTT proof, only `checker.identity` changes.

## The mutation showcase

`blood-pm mutate` is the piece that makes receipts matter. For each `needs`/`fails`
annotation in the package, it drops the annotation, re-runs `blood check`, and
reports:

- **CAUGHT** — the checker refuses the weakened promise, so the annotation is
  load-bearing.
- **SURVIVED** — the checker still passes without it, so the annotation is
  decorative.

This is the Blood analogue of rattle-pm's `contract-mutate-rt` (which asks the same
question of Rattle's `requires`/`ensures` contracts over 288 mutants, report
[here](https://dev.to/zdgsd/a-proof-can-be-valid-and-still-be-a-poor-guarantee-288-contract-mutations-in-rattle-4ffk)).
A receipt that recorded *which annotations the checker pins* would turn that
experiment into a package-manager feature: `blood-pm proof-status` could tell you
which guarantees in your package are load-bearing and which are decorative.

## Requirements

- Python >= 3.11 (the prototype only; the real CLI will be in Blood).
- The `blood` toolchain on PATH, or `BLOOD_BIN` pointing at it. Default lookup is
  `~/.blood/bin/blood`.

## Layout

```
blood-pm              the CLI (check / proof-status / mutate / receipt)
RECEIPT.md            the receipt format spec
tests/                unit tests (receipt hash, parse, mutate)
example/demo/         a minimal Blood package (no effects)
example/effect-demo/  a package with needs/fails annotations, for mutate
```

## Relationship to thorn#24 and rattle-pm

This repo is the reference implementation behind
[anomalyco/thorn#24](https://github.com/anomalyco/thorn/issues/24), which proposes
the receipt layer to thorn. If thorn adopts it, `thorn check` / `thorn
proof-status` become the real home and this prototype steps aside. If the receipt
format belongs in `blood check` instead, the spec transfers unchanged. Either way
the format is the artifact; the CLI is provisional.

The Rattle sibling ([Zdgsd/rattle-pm](https://github.com/Zdgsd/rattle-pm)) is a
v0 package manager for Rattle with the same receipt shape, plus the contract
tooling (contract-diff, contract-mutate-rt, contract-census) that has external
traction. blood-pm is the Blood-side receipt layer, proposed to thorn and
implemented here so the proposal has code behind it.