#!/usr/bin/env python3
"""Quick check of the proposed A353409 terms: factorization, primality, common period,
overpseudoprime property. Runs in seconds. Requires sympy.
This does NOT prove minimality; see independent-rerun/ and original-evidence/ for that."""
from math import prod
from sympy import isprime, n_order
TERMS = {
 8: (369636, [369637, 739273, 1108909, 8131993, 12197989, 20699617, 137134957, 1149937597]),
 9: (369636, [369637, 739273, 1108909, 8131993, 12197989, 20699617, 137134957, 1149937597, 12770184529]),
 10: (26140, [26141, 182981, 392101, 12494921, 40778401, 105971561, 725724821,
              102145892581, 1062982786321, 27598640440321]),
}
VALUES = {
 8: 98117433931341406381352476618801951316878459720486433149,
 9: 1252977736815195675988249271013258909221812482895905512953752551821,
 10: 220234821729163723760451202150015761392848131842422766258893226606689972831789742141,
}
def main():
    ok = True
    for k, (L, ps) in TERMS.items():
        n = prod(ps)
        checks = {
            "product matches": n == VALUES[k],
            "k distinct primes": len(set(ps)) == k and all(isprime(p) for p in ps),
            "every prime has order of 2 equal to L": all(n_order(2, p) == L for p in ps),
            "2^(n-1) = 1 mod n": pow(2, n - 1, n) == 1,
            "2^L = 1 mod n, so every divisor > 1 has order L": pow(2, L, n) == 1,
        }
        for name, v in checks.items():
            ok &= v
            print(f"a({k})  {'PASS' if v else 'FAIL'}  {name}")
        print(f"a({k}) = {n}  ({len(str(n))} digits, period {L})\n")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
