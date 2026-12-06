#!/usr/bin/env python3
"""Replay deterministic windows of every scalar scan block with Python pow."""
import argparse
import csv
import hashlib
from math import prod
from pathlib import Path
import sys

from sympy import factorint, isprime, primerange

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify import TERMS, VALUES

ORDER, KNOWN = TERMS[9]
SIEVE_LIMIT = 10**9
PRESIEVE_LIMIT = 2**20
SCAN_REPORT = ROOT / "validation/runs/2026-12-05-scalar.tsv"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def audit(report, width):
    # Compute both endpoints from the inequality and the progression.
    first = (SIEVE_LIMIT - 1) // ORDER + 1
    last = (VALUES[10] // prod(KNOWN) - 1) // ORDER
    require(ORDER * (first - 1) + 1 <= SIEVE_LIMIT < ORDER * first + 1,
            "wrong lower frontier")
    require(prod(KNOWN) * (ORDER * last + 1) <= VALUES[10]
            < prod(KNOWN) * (ORDER * (last + 1) + 1), "wrong upper frontier")
    small_primes = list(primerange(2, PRESIEVE_LIMIT + 1))
    order_divisors = [ORDER // q for q in factorint(ORDER)]

    def passes_presieve(candidate):
        return all(candidate % q for q in small_primes)

    expected_exact = [p for p in KNOWN if p > SIEVE_LIMIT]
    confirmed_exact = []
    next_first, samples, blocks, hits_checked = first, 0, 0, 0
    with report.open(encoding="ascii", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            a, b = int(row["first_k"]), int(row["last_k"])
            require(next_first == a <= b <= last, f"coverage gap or overlap at {a}")
            hits = [int(p) for p in row["hit_moduli"].split(",") if p]
            require(hits == sorted(set(hits)) and len(hits) == int(row["hits"]),
                    f"wrong hit list for {a}..{b}")
            for p in hits:
                j, rem = divmod(p - 1, ORDER)
                require(a <= j <= b and rem == 0 and pow(2, ORDER, p) == 1
                        and passes_presieve(p), f"incorrect hit {p}")
                if isprime(p) and all(pow(2, exponent, p) != 1 for exponent in order_divisors):
                    confirmed_exact.append(p)

            # Sample both edges and one predetermined interior window per block.
            span = min(width, b - a + 1)
            token = hashlib.sha256(f"A353409 scalar replay {a} {b}".encode("ascii")).digest()
            middle = a + int.from_bytes(token, "big") % (b - a + 2 - span)
            indices = set(range(a, a + span)) | set(range(b - span + 1, b + 1))
            indices.update(range(middle, middle + span))
            listed = set(hits)
            for j in indices:
                p = ORDER * j + 1
                replay_hit = pow(2, ORDER, p) == 1 and passes_presieve(p)
                require(replay_hit == (p in listed), f"sample mismatch at multiplier {j}")
            samples += len(indices)
            hits_checked += len(hits)
            blocks += 1
            next_first = b + 1

    require(next_first == last + 1, "scan ends before the quotient cutoff")
    require(confirmed_exact == expected_exact, "exact-order primes differ from the known list")
    print(f"Checked {blocks:,} contiguous blocks over {first:,}..{last:,}.")
    print(f"Directly replayed {samples:,} sampled multipliers and checked all {hits_checked} reported hits.")
    print(f"Reported exact-order primes above the sieve: {confirmed_exact}.")
    print("The sample checks coverage metadata and tested windows. Full absence still depends on exhaustive replay.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, default=4096, help="multipliers per sampled window")
    parser.add_argument("--report", type=Path, default=SCAN_REPORT)
    args = parser.parse_args()
    if args.width < 1:
        parser.error("--width must be positive")
    audit(args.report, args.width)


if __name__ == "__main__":
    main()
