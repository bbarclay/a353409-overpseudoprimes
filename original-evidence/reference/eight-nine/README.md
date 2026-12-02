# The smallest base-2 overpseudoprimes with eight and nine distinct prime factors

| Distinct primes | Minimum |
| ---: | --- |
| 8 | 98117433931341406381352476618801951316878459720486433149 |
| 9 | 1252977736815195675988249271013258909221812482895905512953752551821 |

Both minima have the same multiplicative order for base 2, namely 369636. The eight-prime minimum is the product of the first eight primes below. The nine-prime minimum is its product with the ninth.

    369637, 739273, 1108909, 8131993,
    12197989, 20699617, 137134957, 1149937597, 12770184529

These primes first appear together at exponent 184818 in the sequence 2ⁿ + 1. If other primes first appear at this exponent, they are larger than the nine displayed here.

## What the results add

Daniel Suteu published these integers as upper bounds for OEIS A353409(8) and A353409(9). His public search program labels the values for five, six, and seven factors as confirmed on September 3, 2022. The same source lists the eight- and nine-factor values as upper bounds. The exhaustive computation here proves both minima. Publication priority for the two proofs is undetermined.

- [OEIS A353409](https://oeis.org/A353409)
- [Daniel Suteu's search program and distinction between confirmed terms and bounds](https://github.com/trizen/experimental-projects/blob/master/oeis-research/Daniel%20Suteu/Smallest%20overpseudoprime%20to%20base%202%20%28A141232%29%20with%20n%20distinct%20prime%20factors/prog.sf)
- [V. Shevelev, G. García-Pulgarín, J. Velásquez-Soto and J. H. Castillo, characterization of base-2 overpseudoprimes](https://cs.uwaterloo.ca/journals/JIS/VOL15/Castillo/castillo2.html)
- [Cunningham Project factor tables, source for auxiliary factorizations](https://homes.cerias.purdue.edu/~ssw/cun/pmain1126.txt)

## Why a finite search proves minimality

For odd h, let ord(h) be the smallest positive integer d for which 2ᵈ ≡ 1 (mod h). An overpseudoprime to base 2 is composite and satisfies ord(h) = ord(N) for every divisor h > 1 of N. Fix k = 8 or k = 9. Call the proposed respective minimum T.

1. The radical of N, formed by taking each prime factor once, inherits this property when it is composite. A minimum with k distinct prime factors is therefore squarefree. Conversely, a product of distinct primes of the same order d has order d modulo every nontrivial divisor, by the Chinese remainder theorem. The search can group primes by order. Within each group its k smallest primes give the smallest possible product.
2. Any k-prime product at most T contains some prime p ≤ floor(T^(1/k)). This limit is 9,976,271 for k = 8 and 22,091,028 for k = 9. By a complete sieve followed by exact order computations using the factorization of p−1, the search identifies every order that can matter, including both odd and even orders.
3. Sieve through a bound R at least as large as floor(T^(1/k)). In each relevant order group retain its first k primes if available, else keep all s < k seen. If their product is P, any completion has product at least P(R+1)^(k−s). When this exceeds T, the group is finished. For k = 8, the sieve finds 630,861 relevant orders, of which 4,628 survive this bound at R = 30,000,000. For k = 9, the sieve finds 1,330,286 relevant orders, of which 6,359 survive at R = 65,000,000.
4. If the smallest possible next prime exceeds floor((T/P)^(1/(k−s))), the group cannot provide a competing product. Otherwise try every integer p ≡ 1 (mod d) up to that floor in increasing order. The compiled loop rejects small-prime multiples (all candidates exceed 43), tests the necessary congruence 2ᵈ ≡ 1 (mod p), and sends survivors to the Python driver. FLINT proves primality and modular tests confirm the exact order. Each accepted next prime updates P and s, producing a justified bound for the remaining search. When s reaches k, test the product.
5. Two shortcuts avoid long searches at certain small orders. For each prime q | d, strip from 2ᵈ−1 every power of every prime shared with 2^(d/q)−1. The remaining integer contains precisely the primes of order d, with full multiplicities. For twenty-two specified orders, explicit prime lists are checked for primality, exact order, and complete coverage by exact division. For some other small orders, the remaining unfactored product is provably too small to support the required number of further primes or is itself prime. Each shortcut relies on arithmetic verified within the program.
6. The program tests the proposed factors and locates every order whose smallest k-prime product is at most T. For both k, only order 369636 qualifies. Its minimum equals the respective target. The tests use integer arithmetic throughout.

## Reproduction

Requires Python 3.10 or newer, python-flint, and a C++17 compiler supporting unsigned 128-bit integers. Tested on 64-bit Linux with GCC and python-flint 0.9.0. From the extracted directory run

    python -m pip install python-flint
    python verify.py --factors 8
    python verify.py --factors 8 --sieve-limit 45000000
    python verify.py --factors 9
    python verify.py --factors 9 --sieve-limit 85000000

Each run compiles the included C++ helper in a temporary directory. No downloads are required after dependencies are installed. Changing the sieve limit shifts work between the initial grouping of primes and the subsequent search. The four logs record runs from the same software using the indicated limits. The JSON supplies twenty-two auxiliary factorizations. The program independently verifies them from their orders at the start of each run.
