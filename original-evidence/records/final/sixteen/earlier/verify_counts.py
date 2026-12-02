"""Verify the first-appearance factors and reproduce the three record positions.

Requirements: Python 3.10+, python-flint, sympy. Run: python verify_counts.py
The default verifies every ledger row. To verify one row use, for example,
python verify_counts.py --exponent 1370
"""
import argparse
import json
from itertools import combinations
from math import gcd, prod
from pathlib import Path

from flint import fmpz
from sympy import factorint


def first_appearance_part(n):
    value = 2**n + 1
    for q in factorint(n):
        if q == 2:
            continue
        # If a divisor first occurs at exponent r<n, then n/r is odd and
        # contains a prime q. That divisor also occurs at exponent n/q.
        earlier = 2**(n//q) + 1
        common = gcd(earlier, value)
        while common > 1:
            value //= common
            common = gcd(earlier, value)
    return value


def verify(row):
    n = row['n']
    primes = [int(p) for p in row['primes']]
    exponents = row['multiplicities']
    residuals = [int(c) for c in row['composite_residuals']]
    if n == 0:
        if (primes, exponents, residuals, row['exact_count'], row['lower_bound']) != ([2], [1], [], 1, 1):
            raise ValueError("The initial term must be 2")
        return
    if len(primes) != len(exponents) or any(e < 1 for e in exponents):
        raise ValueError(f"Invalid multiplicities at {n}")
    if any(gcd(a,b) != 1 for a,b in combinations(primes+residuals,2)):
        raise ValueError(f"Overlapping factors at {n}")
    reconstructed = prod(p**e for p,e in zip(primes,exponents))*prod(residuals)
    if reconstructed != first_appearance_part(n):
        raise ValueError(f"Incomplete product at {n}")
    order = 2*n
    divisors = list(factorint(order))
    for p in primes:
        if not fmpz(p).is_prime() or pow(2,n,p) != p-1:
            raise ValueError(f"Primality or divisibility failed at {n}")
        if any(pow(2,order//q,p) == 1 for q in divisors):
            raise ValueError(f"An earlier term contains this prime at {n}")
    for c in residuals:
        if c <= 1 or fmpz(c).is_prime() or fmpz(c).is_perfect_power():
            raise ValueError(f"Composite residual check failed at {n}")
    if row['exact_count'] != (None if residuals else len(primes)):
        raise ValueError(f"Incorrect exact count at {n}")
    if row['lower_bound'] != len(primes) + 2*len(residuals):
        raise ValueError(f"Incorrect lower bound at {n}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exponent', type=int)
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name('prime_counts.json').read_text())
    rows = {row['n']: row for row in data['rows']}
    if args.exponent is not None:
        row = rows[args.exponent]
        verify(row)
        print(json.dumps(row, indent=2))
        return
    required = set(range(1371)) | set(range(2,2403,4))
    if set(rows) != required or len(rows) != len(data['rows']):
        raise ValueError("Missing or duplicate exponents")
    for n in sorted(rows):
        verify(rows[n])
    for k in (13,14,15):
        starts = [n for n in range(2,2400,4) if rows[n]['exact_count'] == k]
        earliest_at_least = min(n for n in range(2,2400,4) if rows[n]['exact_count'] >= k)
        print(f"{k}: first exact family exponent {min(starts)}, first at least {earliest_at_least}")
    if any(rows[n]["exact_count"] is None for n in range(2,2400,4)):
        raise ValueError("Family rows through 2398 must be exact")
    candidates = [n for n in range(1371) if rows[n]['exact_count'] == 13 or
                  (rows[n]['exact_count'] is None and rows[n]['lower_bound'] <= 13)]
    print("Candidates for the unrestricted first 13:", candidates)
    print("Verified",len(rows),"exponents")


if __name__ == '__main__':
    main()
