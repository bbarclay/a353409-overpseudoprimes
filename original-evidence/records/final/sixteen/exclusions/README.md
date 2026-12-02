# Excluding 82 exponents in the search for the first sixteen

The family consists of n = 2 modulo 4. The previous verification checked every family exponent through 2398, finding at most fifteen first-appearance prime divisors at each exponent. The certificate at exponent 5402 establishes at least sixteen. Between 2402 and 5402 inclusive are 751 family exponents.

The 82 exponents listed in exact82.json each have a fully verified decomposition of the first-appearance part of 2ⁿ + 1. The largest count in these rows is fourteen. Removing them leaves the 669 candidates listed in candidate669.json, including 5402. The list gives a necessary condition for the first family exponent to reach sixteen. Each of its 668 earlier entries may have additional prime factors in its unfactored remainder.

To recheck each exact exclusion, install python-flint and sympy and run

    python verify_rows.py exact82.json

For each exponent, the program constructs Φ₂ₙ(2), removes the primes also dividing 2n, and checks that the listed primes exhaust the remaining part. It proves primality and verifies that 2 has order exactly 2n modulo each prime. The source records were the public Cunningham tables, the Mers Project archive, and FactorDB. All checks run offline.
