"""Audit the final search records and the winning factorization. Requires python-flint.

This quick audit validates reported hits and interval boundaries. To repeat
the sieve, including checks on every modulus absent from the hit list, use verify.py.
"""
import csv
import hashlib
import json
from math import prod
from pathlib import Path

from flint import fmpz
from verify import D, SEED, T, WITNESS, prime_has_order

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    directory = Path(__file__).with_name("run-evidence")
    raw_ledger = (directory / "passed_ranges.tsv").read_bytes()
    summary = json.loads((directory / "result.json").read_text())
    require(hashlib.sha256(raw_ledger).hexdigest() == summary["sha256_ranges_tsv"],
            "The ledger checksum differs")
    require(prod(WITNESS) == T and len(set(WITNESS)) == 10
            and all(prime_has_order(p, 26140) for p in WITNESS), "Bad winning factors")
    require(len(set(SEED)) == 9 and all(prime_has_order(p, D) for p in SEED), "Bad nine-prime prefix")
    high = T // prod(SEED)
    next_k = (10**15 - 1) // D + 1
    final_k = (high - 1) // D
    rows = list(csv.DictReader(raw_ledger.decode().splitlines(), delimiter="\t"))
    reported = []
    total_survivors = 0
    for row in rows:
        low, top = int(row["first_k"]), int(row["last_k"])
        require(low == next_k and low <= top <= final_k, "Gap or overlap in ledger")
        hits = [int(x) for x in row["hit_moduli"].split(",") if x]
        require(len(hits) == int(row["negative_one_residues"]), "Inconsistent hit count")
        for h in hits:
            require((h-1) % D == 0 and low <= (h-1)//D <= top, "Misplaced residue")
            require(pow(2, D//2, h) == h-1, "Incorrect residue")
        next_k = top+1
        total_survivors += int(row["moduli_after_presieve"])
        reported.extend(hits)
    require(next_k == final_k+1 and total_survivors == summary["moduli_after_presieve"],
            "Incomplete interval or total")
    facts = dict(summary["hits_and_prime_factorizations"])
    require(len(reported) == len(set(reported)) and set(reported) == set(facts),
            "Duplicate or missing modulus")
    primes = []
    for h, factors in facts.items():
        factors = {int(k): e for k, e in factors.items()}
        require(prod(k**e for k, e in factors.items()) == h
                and all(e >= 1 and fmpz(k).is_prime() for k,e in factors.items()),
                "Bad prime factorization")
        if fmpz(h).is_prime():
            primes.append(h)
            require(prime_has_order(h, 123212) and not prime_has_order(h, D),
                    "Unexpected prime order")
    require(primes == [136345794094532497] and len(reported) == 18, "Unexpected hit list")
    require(total_survivors == 76523096733, "Unexpected survivor count")
    print(f"{len(rows)} contiguous ranges end at multiplier {final_k}.")
    print(f"{total_survivors} survivors; 17 composite hits, 1 prime hit of order 123212.")
    print("Winning product of ten proven primes of order 26140:", T)

if __name__ == "__main__":
    main()
