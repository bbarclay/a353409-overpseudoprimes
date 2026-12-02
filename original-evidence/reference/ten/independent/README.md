# Independent check of the ten-prime minimum search

The primary search creates a binary stream of pairs (odd prime p, multiplicative order d of 2 modulo p) in increasing prime order. Each record is the little-endian 64-bit integer ((d << 32) | p). This second implementation reads the prefix through p = 750,000,000, checks its ascending order and verifies that d divides p−1 for every record. It shares that input with the primary search. Separate order and prime validation of the input is part of the primary evidence.

Requires Python 3, SymPy, python-flint, a C++17 compiler and GMP development headers, on a 64-bit little-endian Linux system. From this directory run

    python verify.py /path/to/order_data.bin

This sort-and-group pass retains all order groups and uses the integer lower bound P(R+1)^(10−s). Here P is the product of the s smallest known primes of the order d, s ≤ 10, and R = 750,000,000. For any order with no prime in the sieve, every ten-prime product exceeds R^10, which already exceeds the target. Of 37,252,742 observed groups, exactly 19,138 remain. The Python driver verifies every auxiliary factorization in hints.json using FLINT primality tests, exact order tests, and independent reconstruction of the cyclotomic primitive part by the Möbius formula. It closes the other orders by scanning candidate primes congruent to 1 modulo lcm(2,d) in ascending order. An exact root bound limits the next factor at each step.

The C++ scan implements Montgomery multiplication for odd moduli below 2^62. On long intervals it sieves with primes through 65,000. Short intervals use direct trial filters. A hit is independently checked for primality and exact multiplicative order in Python. The only order intentionally capped in the default run is 369636. Its nine smallest primes are listed, followed by a verified cutoff at 150,000,000,000,000. Running with --full performs a slower exhaustive search for the tenth prime of that order up to the cutoff specified by the candidate product. The main investigation includes a faster, separately implemented verification of this final interval.

The ten factors at period 26140 were identified from the Mers Project's public factorizations, and the product is checked without relying on the source. The standalone file larger_witnesses.json also contains independently validated upper-bound examples with eleven, twelve, and thirteen factors.

[Mers Project data](https://mers.sourceforge.io/mersenne.html)

To generate the shared input from this directory, run the following two commands. The main verifier generates the same file in temporary storage.

    c++ -std=c++17 -O3 ../prime_orders.cpp -o prime_orders
    ./prime_orders 1000000000 order_data.bin

To validate that input independently, compile ../check_orders.cpp by the same command under the executable name check_orders and run ./check_orders 1000000000 order_data.bin before invoking verify.py.
