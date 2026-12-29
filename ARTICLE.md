# Which of your guarantees are decorative? Mutation-test your Blood promises

Every package manager says "this package is checked." None of them says checked
*by what*, at *which revision*, or whether the check actually *pins anything*.
That gap is what [blood-pm](https://github.com/Zdgsd/blood-pm) fills, and the
piece that makes it worth talking about is a two-line experiment: drop a promise
from a function signature, re-run the checker, and see whether it notices.

## The experiment

Blood has an effect system. A function declares the services it uses and the
errors it can raise:

```blood
pub fn uses_stdio() -> u8 needs { std.sys.Stdio } {
    0
}

pub fn checked(n: u64) -> u64 fails { TooBig } {
    if n > 100 { fail TooBig { n } } else { n }
}
```

`blood-pm mutate` takes each `needs`/`fails` annotation, deletes it, re-runs
`blood check`, and reports what happened:

```
baseline: pass  |  2 effect annotation(s) to weaken

  SURVIVED  drop needs { std.sys.Stdio }
  CAUGHT    drop fails { TooBig }

1 caught, 1 survived
survivors are the promises the checker does NOT pin: decorative, not load-bearing
```

The `needs { std.sys.Stdio }` survives. The body is `0`; it never touches Stdio.
The promise is decorative, and the checker does not catch its removal. The
`fails { TooBig }` is caught: the failure row is load-bearing, the checker
refuses the weakened signature.

That is the question a package manager should answer and almost none do. A
registry consumes a package's guarantees. If half the guarantees are comments the
checker never reads, the registry is consuming decoration. `blood-pm mutate` tells
you which is which, per package, in one command.

## Why this is a receipt problem, not a mutation problem

The mutate showcase only works because a *receipt* exists. A receipt is a record
that binds a checker result to three things:

1. the exact package revision (`git rev-parse HEAD`, or a canonical package-tree
   hash when there is no git),
2. the spec files it judged (every `*.blood` file, with its content hash),
3. the checker identity that judged it (`blood-check 0.0.23`, or `antt`).

Without that binding, "this package is checked" is a manifest claim. Two
packages with the same name and different revisions can share a stale receipt and
nothing notices. The receipt makes the claim falsifiable: change a file and the
receipt no longer matches; swap the checker and the identity is wrong.

The receipt is a JSON record with a canonical hash over its sorted-key
serialization, so it is tamper-evident: edit any field and the `receipt` hash
stops recomputing. `blood-pm receipt` validates it. Signing (a detached signature
over the canonical record) is a natural v1 addition once a registry consumes
receipts; the format leaves room for it.

## One format, many checkers

The receipt format is registry-independent on purpose. The same shape carries a
Blood ownership verdict (`checker.identity: "blood-check"`) or a Rattle AnTT
proof (`checker.identity: "antt"`). Only the identity changes.

That is not an accident. The sibling project, [rattle-pm](https://github.com/Zdgsd/rattle-pm),
is a package manager for Rattle (the proof-oriented language) and ships the same
receipt shape, plus the contract tooling that gave it traction: `contract-mutate-rt`
asks the AnTT prover whether a weakened `requires`/`ensures` contract still passes,
over 288 mutants ([report](https://dev.to/zdgsd/a-proof-can-be-valid-and-still-be-a-poor-guarantee-288-contract-mutations-in-rattle-4ffk)).
blood-pm is the Blood-side instance of the same format. One receipt format, two
checkers. A registry that speaks receipts does not care whether the evidence came
from an ownership checker or a prover.

## How it relates to thorn and blood pkg

Blood already has two package managers: `blood pkg` (built into the compiler) and
[thorn](https://github.com/anomalyco/thorn) (a registry, lockfile and sandboxed
build system, written in Blood). Neither records receipts. blood-pm is not a third
package manager competing with them; it is the evidence layer they lack, proposed
to thorn as [thorn#24](https://github.com/anomalyco/thorn/issues/24) with a
working reference implementation behind the issue.

If thorn adopts it, `thorn check` / `thorn proof-status` become the real home and
the prototype steps aside. If the receipt format belongs in `blood check` instead,
the spec transfers unchanged. Either way the format is the artifact; the CLI is
provisional. That is the honest framing: blood-pm exists so thorn#24 has code
behind it, not so there is a third PM.

## What it is, honestly

v0 prototype. Python >= 3.11, runs against the real `blood` toolchain (0.0.23).
The receipt format, the check/proof-status workflow and the mutation showcase all
work today. What is missing:

- the real CLI, which will live in the compiler (`cli/blood-pm/`, written in
  Blood, the way thorn is written in Blood),
- registry consumption (wiring receipts into a thorn registry snapshot),
- publishing CI and a website,
- cross-checker receipts generalized beyond `blood-check`.

The receipt format is the part that transfers. The CLI is a prototype that
validates the format and the workflow first, the same pattern rattle-pm uses.

## Try it

```
git clone https://github.com/Zdgsd/blood-pm
cd blood-pm
./blood-pm check example/effect-demo     # record a receipt
./blood-pm proof-status example/effect-demo   # render the verdict table
./blood-pm mutate example/effect-demo    # which promises are decorative?
```

The mutate output is the hook. Drop a promise, see if the checker notices. The
ones that survive are the ones your registry is shipping as decoration.

---

*blood-pm is the reference implementation behind
[thorn#24](https://github.com/anomalyco/thorn/issues/24). The Rattle sibling is
[rattle-pm](https://github.com/Zdgsd/rattle-pm). One receipt format, many
checkers.*