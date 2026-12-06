# Lean checks for A353409

The Lean kernel checks these parts of the argument:

- Passing to the radical preserves the distinct prime count and the common order. A product of distinct primes of the same positive order qualifies.
- The smallest-factor cutoff, the exchange argument for taking the smallest primes, the admissible progression and the integer bound for a completion. The global minimality theorem states the remaining exhaustive-search premise explicitly.
- Primality, exact orders and products for the witnesses at 8, 9, 10 and 11 factors, with Lucas certificates. The eleven-factor witness gives an upper bound for a(11).
- The order-369636 progression, the half-power condition at primes of exact even order, the exact quotient cutoff, and coverage of the 476 reported scalar intervals.
- The congruences and classification of all 26 recorded scalar hits. The implication excluding a tenth prime takes completeness of the hit log as a premise.

The Python generator proposes certificates and transcribes the scalar interval endpoints. Lean checks the resulting proofs in its kernel. The axiom report uses the standard Lean axioms and the proofs contain no `sorry` or `native_decide`.

The separate ledger generator checks all 9,845 terminal rows numerically. For 9,581 rows it checks the integer product bound directly. For 242 cofactor rows and 18 complete-factorization rows it independently recomputes the residual of 2^L−1 by successive gcd removal. Lean checks why this removal retains every unseen prime of exact order. For the completely factored classes it tests every k-element sublist of the reported factors. Its completeness theorem takes the reported factors' primality as a premise, which the existing deterministic and PARI checks address. The other four rows are the three winning products and the quotient cutoff for the exceptional scan.

Full minimality still depends on exhaustiveness of the underlying prime and progression searches. The Lean checks establish that the reported block endpoints cover the interval and that the reported hits are classified correctly. A proof that the programs test every required modulus and report every hit remains open in this project.

## Run the checks

[GitHub Actions](https://github.com/bbarclay/a353409-overpseudoprimes/actions/workflows/validation.yml) regenerates both Lean files and checks them on Linux.

Use Lean v4.36.0, Mathlib revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (tag v4.36.0), and the Python requirements from the repository. An [Elan installation](https://leanprover-community.github.io/get_started.html) selects the Lean version from Mathlib’s toolchain file.

From the A353409 repository root:

```bash
python -m pip install -r validation/requirements.txt
generated=$(mktemp -d)
python formal/generate_checks.py > "$generated/CheckA353409.lean"
python formal/generate_ledger_checks.py > "$generated/CheckLedger.lean"
git clone --depth 1 --branch v4.36.0 https://github.com/leanprover-community/mathlib4.git "$generated/mathlib"
(
  cd "$generated/mathlib"
  test "$(git rev-parse HEAD)" = fc4f59e577feb1a4956671bc04ac18aaaf8cd842
  lake exe cache get Mathlib/Data/List/Sublists.lean Mathlib/Data/Nat/GCD/BigOperators.lean Mathlib/Data/Nat/Squarefree.lean Mathlib/Data/ZMod/Basic.lean Mathlib/FieldTheory/Finite/Basic.lean Mathlib/GroupTheory/OrderOfElement.lean Mathlib/Tactic.lean Mathlib/Tactic/Primality/Lucas.lean
  lake env lean "$generated/CheckA353409.lean"
  lake env lean "$generated/CheckLedger.lean"
)
```

For a separate implementation check, run `python validation/check_scan_windows.py`. This uses Python modular exponentiation across the edges and a deterministic interior window of every scalar block. It directly rechecked 5,849,088 multipliers and all 26 recorded hits. The exhaustive replay instructions remain in the [validation guide](../validation/README.md).
