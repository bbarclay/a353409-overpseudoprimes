#!/usr/bin/env python3
"""Emit Lean checks for the four witnesses and the scalar block boundaries."""
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys

from sympy import factorint, integer_nthroot, isprime, primitive_root

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from verify import TERMS, VALUES


@lru_cache(maxsize=None)
def certify_prime(p):
    """Emit a proof using small trial certificates or recursive Lucas certificates."""
    if p < 100:
        print(f"theorem prime_{p} : Nat.Prime {p} := by norm_num")
        return

    factors = factorint(p - 1)
    for q in factors:
        certify_prime(q)
    names = ", ".join(f"prime_{q}" for q in factors)
    print(f"""theorem prime_{p} : Nat.Prime {p} :=
  Mathlib.Tactic.Primality.prime_of_lucasCheck
    (p := {p}) (a := {int(primitive_root(p))}) (factorization := {lean_factors(factors)})
    (by simp [{names}]) (by decide +kernel)
""")


def lean_factors(factors):
    return "[" + ", ".join(f"({q}, {power})" for q, power in factors.items()) + "]"


def certify_order(name, p, period):
    factors = factorint(period)
    for q in factors:
        certify_prime(q)
    cert_names = ", ".join(f"prime_{q}" for q in factors)
    print(f"""theorem {name} : baseOrder {p} = {period} :=
  order_certificate (fs := {lean_factors(factors)})
    (by simp [{cert_names}])
    (by decide) (by decide +kernel)
    (by simp only [List.forall_mem_cons]; decide +kernel)
""")


def emit_witness(k, target, period, primes):
    for p in primes:
        certify_prime(p)
        certify_order(f"order_{k}_{p}", p, period)

    prime_names = ", ".join(f"prime_{p}" for p in primes)
    order_names = ", ".join(f"order_{k}_{p}" for p in primes)
    print(f"""theorem witness_{k} : Qualifies {target} {k} :=
  witness_from_prime_list (ps := {primes}) (L := {period})
    (by decide) (by decide) (by decide) (by decide) (by decide)
    (by simp [{prime_names}])
    (by simp [{order_names}])
""")
    if k in VALUES:
        cutoff = int(integer_nthroot(target, k)[0])
        print(f"theorem cutoff_{k} : {cutoff}^{k} ≤ {target} ∧ {target} < ({cutoff}+1)^{k} := by decide")


def emit_hit_checks(rows):
    hits = [int(p) for row in rows for p in row["hit_moduli"].split(",") if p]
    classified = []
    for p in hits:
        if isprime(p):
            certify_prime(p)
            order = 369636
            for q in factorint(order):
                while order % q == 0 and pow(2, order // q, p) == 1:
                    order //= q
            certify_order(f"hit_order_{p}", p, order)
            classified.append(f"hit_order_{p}")
        else:
            q = next(iter(factorint(p)))
            print(f"""theorem hit_composite_{p} : ¬ Nat.Prime {p} := by
  intro hp
  have h : {q} = 1 ∨ {q} = {p} := (Nat.dvd_prime hp).mp (by decide)
  omega
""")
            classified.append(f"hit_composite_{p}")
    print(f"""def scalarHits : List ℕ := {hits}

theorem scalar_hit_residues :
    ∀ p ∈ scalarHits, Mathlib.Tactic.Primality.powMod 2 369636 p = 1 := by
  simp only [scalarHits, List.forall_mem_cons]
  decide +kernel

theorem scalar_exact_hits {{p : ℕ}} (hp : p ∈ scalarHits) (hprime : p.Prime)
    (ho : baseOrder p = 369636) : p = 1149937597 ∨ p = 12770184529 := by
  suffices h : ∀ q ∈ scalarHits, q.Prime → baseOrder q = 369636 →
      q = 1149937597 ∨ q = 12770184529 from h p hp hprime ho
  simp [scalarHits, {", ".join(classified)}]

/-- If the scalar hit log is exhaustive for eligible primes, there is no tenth prime in budget. -/
theorem no_tenth_from_complete_log
    (searched : ∀ p, p.Prime → baseOrder p = 369636 →
      (∃ block ∈ scalarBlocks, ∃ j, block.1 ≤ j ∧ j ≤ block.2 ∧ p = 369636 * j + 1) →
      p ∈ scalarHits) :
    ¬ ∃ p, p.Prime ∧ baseOrder p = 369636 ∧
      12770184529 < p ∧ nineProduct * p ≤ candidate10 := by
  rintro ⟨p, hp, ho, hninth, hbudget⟩
  have hpSieve : 10 ^ 9 < p := by omega
  obtain ⟨j, hj, hfirst, hlast⟩ := exceptional_prime_in_range hp ho hpSieve hbudget
  obtain ⟨block, hb, hlo, hhi⟩ := covered_by_adjacent scalar_report_adjacent hfirst hlast
  have hit := searched p hp ho ⟨block, hb, j, hlo, hhi, hj⟩
  have := scalar_exact_hits hit hp ho
  omega
""")


def main():
    print((HERE / "A353409.lean").read_text())
    print("set_option maxRecDepth 8192")
    print("set_option maxHeartbeats 10000000")
    print("namespace A353409")
    for k, (period, primes) in TERMS.items():
        emit_witness(k, VALUES[k], period, primes)
    upper = json.loads((ROOT / "validation/additional-witnesses.json").read_text())["11"]
    emit_witness(11, int(upper["product"]), upper["order"], list(map(int, upper["primes"])))

    print(f"""theorem upper_bound_11 {{a : ℕ}} (ha : IsLeast {{n | Qualifies n 11}} a) :
    a ≤ {upper["product"]} := ha.2 witness_11
""")

    with (ROOT / "validation/runs/2026-12-05-scalar.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    bounds = [f"({int(row['first_k'])}, {int(row['last_k'])})" for row in rows]
    print("def scalarBlocks : List (ℕ × ℕ) := [")
    print(",\n".join("  " + bound for bound in bounds))
    print("""]

theorem scalar_report_adjacent : adjacent 2706 scalarBlocks 475519543516 = true := by decide

theorem exceptional_multiplier_has_block {j : ℕ}
    (hlo : 10 ^ 9 < 369636 * j + 1)
    (hhi : nineProduct * (369636 * j + 1) ≤ candidate10) :
    ∃ block ∈ scalarBlocks, block.1 ≤ j ∧ j ≤ block.2 := by
  obtain ⟨hfirst, hlast⟩ := exceptional_interval hlo hhi
  exact covered_by_adjacent scalar_report_adjacent hfirst hlast
""")
    emit_hit_checks(rows)
    for name in ("minimum_from_search", "witness_8", "witness_9", "witness_10",
                 "witness_11", "upper_bound_11", "exceptional_multiplier_has_block",
                 "scalar_hit_residues", "scalar_exact_hits", "no_tenth_from_complete_log"):
        print(f"#print axioms {name}")
    print("end A353409")


if __name__ == "__main__":
    main()
