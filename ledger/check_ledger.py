#!/usr/bin/env python3
"""Check exact arithmetic and coverage within the supplied survivor ledger."""
import argparse
import json
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from math import prod
from pathlib import Path

from sympy import divisors, integer_nthroot, isprime, mobius, primefactors

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify import TERMS, VALUES

HERE = Path(__file__).resolve().parent
SIEVE_LIMIT = 10**9
SCAN_PERIOD = 369636
LIMIT64 = 1 << 64
COUNTS = {
    8: dict(ELIM_BOUND=64, ELIM_COFACTOR=16, FACTORED=6, FULL=1),
    9: dict(ELIM_BOUND=95, ELIM_COFACTOR=28, FACTORED=6, FULL=1),
    10: dict(ELIM_BOUND=9422, ELIM_COFACTOR=198, FACTORED=6, SCAN=1, FULL=1),
}

def require(condition, detail):
    if not condition:
        raise ValueError(detail)

@lru_cache(maxsize=None)
def order_factors(period):
    return tuple(map(int, primefactors(period)))

def has_order(p, period):
    return pow(2, period, p) == 1 and all(
        pow(2, period // q, p) != 1 for q in order_factors(period)
    )

def cofactor(period, primes):
    numerator = denominator = 1
    for divisor in divisors(period):
        mu = mobius(period // divisor)
        if mu == 1:
            numerator *= (1 << divisor) - 1
        elif mu == -1:
            denominator *= (1 << divisor) - 1
    value, remainder = divmod(numerator, denominator)
    require(remainder == 0, f"nonintegral cyclotomic value at {period}")
    for p in primes:
        value, remainder = divmod(value, p)
        require(remainder == 0, f"claimed prime {p} does not divide Phi_{period}(2)")
        while value % p == 0:
            value //= p
    # A nonprimitive prime divisor of Phi_period(2) divides period.
    for q in order_factors(period):
        while value % q == 0:
            value //= q
    return value

def prove_large_primes(primes, gp):
    if not primes:
        return
    certificates = json.loads((HERE / "primecerts.json").read_text())
    selected = []
    for p in sorted(primes):
        certificate = certificates[str(p)]
        require(isinstance(certificate, list) and certificate[0][0] == p,
                f"certificate does not name {p}")
        selected.append(certificate)
    data = json.dumps(selected, separators=(",", ":"))
    # Embedded values are JSON arrays and integers parsed from repository data.
    require(all(ch in "[]0123456789,-" for ch in data), "invalid PARI certificate encoding")
    output = subprocess.run(
        [gp, "-fq"], input=f"v={data};\nif(vecmin(apply(primecertisvalid,v)),print(\"CERTIFICATES OK\"));\n",
        text=True, capture_output=True, check=True,
    )
    require(output.stdout.strip() == "CERTIFICATES OK" and not output.stderr,
            f"PARI primality certificate check failed: {output.stderr.strip()}")

def read_survivors(path, k, target, cutoff):
    survivors = {}
    for line in path.read_text().splitlines():
        period, count, *primes = map(int, line.split())
        require(period > 1 and period not in survivors, f"invalid or duplicate survivor {period}")
        require(0 < count == len(primes) <= k and primes == sorted(set(primes))
                and primes[0] <= cutoff and primes[-1] <= SIEVE_LIMIT,
                f"invalid sieve prefix at {period}")
        stride = period if period % 2 == 0 else 2 * period
        first = (SIEVE_LIMIT + stride - 1) // stride
        lower = prod(primes) * prod(stride * (first + i) + 1 for i in range(k - count))
        require(lower <= target, f"survivor {period} should have been eliminated")
        survivors[period] = primes
    return survivors

def check(k, ledger, survivor_file, gp):
    target = VALUES[k]
    cutoff = int(integer_nthroot(target, k)[0])
    require(cutoff**k <= target < (cutoff + 1)**k, "incorrect root cutoff")
    survivors = read_survivors(survivor_file, k, target, cutoff)
    counts = Counter()
    large_primes = set()
    winners = []
    seen = set()
    for line in ledger.read_text().splitlines():
        disposition, *fields = line.split()
        period, ceiling, count, *primes = map(int, fields)
        require(period in survivors and period not in seen, f"unexpected or duplicate period {period}")
        seen.add(period)
        require(count == len(primes) and primes == sorted(set(primes)),
                f"wrong prime count or ordering at {period}")
        require(primes[:len(survivors[period])] == survivors[period],
                f"ledger and sieve disagree at {period}")
        for p in primes:
            require(p > 2 and has_order(p, period), f"wrong order for {p} at {period}")
            if p < LIMIT64:
                require(isprime(p), f"composite {p} at {period}")
            else:
                large_primes.add(p)
        remaining = k - count
        known = prod(primes)
        require(disposition == "FACTORED" or (primes[-1] <= ceiling and ceiling >= 1),
                f"prime above recorded ceiling at {period}")
        if disposition == "ELIM_BOUND":
            require(remaining >= 0 and known * (ceiling + 1)**remaining > target, line)
        elif disposition == "ELIM_COFACTOR":
            require(remaining > 0 and cofactor(period, primes) < (ceiling + 1)**remaining, line)
        elif disposition == "FACTORED":
            require(ceiling == 0 and cofactor(period, primes) == 1, line)
            require(count < k or prod(primes[:k]) > target, line)
        elif disposition == "SCAN":
            require(k == 10 and period == SCAN_PERIOD and remaining == 1
                    and ceiling == target // known and primes == TERMS[9][1], line)
        elif disposition == "FULL":
            require(count == k and ceiling == primes[-1] and known >= target, line)
            if known == target:
                winners.append((period, primes))
        else:
            raise ValueError(f"unknown disposition {disposition}")
        counts[disposition] += 1
    require(seen == survivors.keys(), "some survivors have no terminal record")
    require(counts == COUNTS[k], f"unexpected disposition counts: {counts}")
    require(winners == [TERMS[k]], "unexpected winning factorization")
    prove_large_primes(large_primes, gp)
    print(f"a({k}) ledger OK. Cutoff {cutoff:,}, {len(seen):,} survivors, {dict(counts)}")
    print(f"  Winning period {winners[0][0]:,}. Checked {len(large_primes)} large prime certificates.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("k", type=int, choices=VALUES)
    parser.add_argument("ledger", type=Path, nargs="?")
    parser.add_argument("survivors", type=Path, nargs="?")
    parser.add_argument("--gp", default="gp")
    args = parser.parse_args()
    check(args.k, args.ledger or HERE / f"ledger_a{args.k}.txt",
          args.survivors or HERE / f"surv{args.k}.txt", args.gp)

if __name__ == "__main__":
    main()
