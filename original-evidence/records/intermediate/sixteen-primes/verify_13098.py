"""Verify the lower bound of 16 first-appearance primes for 2^13098 + 1.

Place novel_case_13098.json beside this file, install python-flint and sympy,
and run python verify_13098.py. All checks work offline.
"""
import json
from itertools import combinations
from math import gcd, prod
from pathlib import Path

from flint import fmpz
from sympy import divisors, factorint, integer_nthroot, mobius, primerange


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    row = json.loads(Path(__file__).with_name("novel_case_13098.json").read_text())
    exponent = row["n"]
    check(exponent == 13098, "Unexpected sequence exponent")
    order = 2 * exponent
    primes = [int(value) for value in row["primes"]]
    remainders = [int(value) for value in row["composite_residuals"]]
    factors = primes + remainders

    # Phi_order(2) from the Möbius product, followed by removal of any
    # nonprimitive factors, whose prime divisors must divide the order.
    powers = [(d, int(mobius(order // d))) for d in divisors(order)]
    top = prod(2**d - 1 for d, mu in powers if mu == 1)
    bottom = prod(2**d - 1 for d, mu in powers if mu == -1)
    primitive, remainder = divmod(top, bottom)
    check(remainder == 0, "Nonintegral cyclotomic product")
    while (common := gcd(order, primitive)) > 1:
        primitive //= common

    check(all(value > 1 for value in factors), "Factor out of range")
    check(prod(factors) == primitive, "Incomplete product")
    check(all(gcd(x, y) == 1 for x, y in combinations(factors, 2)), "Factors overlap")

    for value in primes:
        check(fmpz(value).is_prime(), "A listed prime is composite")
        check(pow(2, exponent, value) == value - 1, "Divisibility failure")
        check(all(pow(2, order // q, value) != 1 for q in factorint(order)),
              "Multiplicative order is too small")

    for value in remainders:
        check(gcd(3, value) == 1 and pow(3, value - 1, value) != 1,
              "Invalid base-3 compositeness witness")
        # Every nontrivial perfect power has a prime exponent below
        # its bit length. Each integer_nthroot check uses exact arithmetic.
        for q in primerange(2, value.bit_length()):
            check(not integer_nthroot(value, q)[1], "A remainder is a perfect power")

    lower_bound = len(primes) + 2 * len(remainders)
    print(f"Exponent {exponent}: {len(primes)} identified primes and "
          f"{len(remainders)} coprime composite remainders, "
          f"at least {lower_bound} distinct first-appearance primes.")


if __name__ == "__main__":
    main()
