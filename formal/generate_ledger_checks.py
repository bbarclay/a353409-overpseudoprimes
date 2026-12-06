#!/usr/bin/env python3
"""Emit kernel checks of the arithmetic for every exact terminal ledger row."""
from collections import Counter
from math import gcd
from pathlib import Path
import sys

from sympy import divisors

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from verify import TERMS, VALUES

DISPOSITIONS = {
    "ELIM_BOUND": "productCheck",
    "ELIM_COFACTOR": "cofactorCheck",
    "FACTORED": "factoredCheck",
}


def strip_schedule(period):
    """Find a small schedule of proper exponents whose gcds remove inherited factors."""
    remainder = (1 << period) - 1
    exponents = []
    for e in divisors(period)[:-1]:
        blocker = (1 << e) - 1
        while (shared := gcd(remainder, blocker)) > 1:
            remainder //= shared
            exponents.append(e)
    return exponents


def emit_checks(k, disposition, rows):
    checker = DISPOSITIONS[disposition]
    operation = f"{checker} {k}" if disposition == "ELIM_COFACTOR" else f"{checker} {k} {VALUES[k]}"
    definitions = []
    theorems = []
    for part, first in enumerate(range(0, len(rows), 128), 1):
        name = f"{checker}_rows_{k}_{part}"
        theorem = f"{checker}_part_{k}_{part}"
        definitions.append(name)
        theorems.append(theorem)
        print(f"def {name} : List LedgerRow := [")
        print(",\n".join(rows[first:first + 128]))
        print("]")
        print(f"theorem {theorem} : {name}.all ({operation}) = true := by decide +kernel")
    print(f"def {checker}_rows_{k} := " + " ++ ".join(definitions))
    print(f"theorem {checker}_all_{k} : {checker}_rows_{k}.all ({operation}) = true := by")
    if len(theorems) == 1:
        print(f"  exact {theorems[0]}")
    else:
        print(f"  simp only [{checker}_rows_{k}, List.all_append, {', '.join(theorems)}, Bool.and_self]")
    print(f"#print axioms {checker}_all_{k}")


def emit_ledger(k):
    directory = ROOT / "ledger"
    survivors = {
        int(line.split()[0]) for line in (directory / f"surv{k}.txt").read_text().splitlines()
    }
    counts = Counter()
    seen = set()
    entries = {d: [] for d in DISPOSITIONS}
    for line in (directory / f"ledger_a{k}.txt").read_text().splitlines():
        disposition, period, ceiling, count, *known = line.split()
        period, ceiling, count = map(int, (period, ceiling, count))
        known = list(map(int, known))
        if period in seen or len(known) != count or period not in survivors:
            raise ValueError(f"malformed or extra terminal row for a({k}): {line}")
        seen.add(period)
        counts[disposition] += 1
        if disposition in entries:
            exponents = strip_schedule(period) if disposition != "ELIM_BOUND" else []
            entries[disposition].append(
                f"  ⟨{period}, {ceiling}, {known}, {exponents}⟩"
            )
        elif disposition == "FULL":
            order, primes = TERMS[k]
            if known != primes or period != order or ceiling != primes[-1]:
                raise ValueError(f"unexpected winner row for a({k}): {line}")
            print(f"theorem full_row_{k} : ({known} : List ℕ).prod = {VALUES[k]} := by decide")
        elif disposition == "SCAN" and k == 10:
            order, primes = TERMS[9]
            if known != primes or period != order:
                raise ValueError(f"unexpected exceptional row: {line}")
            print(f"theorem scan_row_ceiling : candidate10 / ({known} : List ℕ).prod = {ceiling} := by decide")
        else:
            raise ValueError(f"unknown disposition: {line}")
    if seen != survivors or counts["FULL"] != 1 or counts["SCAN"] != (k == 10):
        raise ValueError(f"ledger for a({k}) does not match the supplied survivor list")
    print(f'-- a({k}) dispositions: {dict(counts)}')
    for disposition, rows in entries.items():
        emit_checks(k, disposition, rows)


if __name__ == "__main__":
    print((HERE / "A353409.lean").read_text())
    print("set_option maxRecDepth 8192")
    print("set_option maxHeartbeats 10000000")
    print("namespace A353409")
    for k in VALUES:
        emit_ledger(k)
    print("end A353409")
