# Determining the smallest base-2 overpseudoprime with ten distinct prime factors

Let ord(h) denote the least positive d for which 2ᵈ ≡ 1 (mod h), for any odd integer h > 1. A base-2 overpseudoprime is an odd composite integer N for which ord(h) has the same value for every divisor h > 1 of N. OEIS A353409 asks for the smallest such N with a specified number of distinct prime factors. Daniel Suteu's public search reported a 162-digit upper bound for the ten-factor case. [Definition and characterization](https://cs.uwaterloo.ca/journals/JIS/VOL15/Castillo/castillo2.html) · [OEIS A353409](https://oeis.org/A353409) · [Suteu's published bound](https://github.com/trizen/experimental-projects/blob/master/pseudoprimes/programs/overpseudoprimes_with_n_factors_cached.pl)

**The exact minimum is**

    T = 220234821729163723760451202150015761392848131842422766258893226606689972831789742141.

Its ten distinct prime divisors, in increasing order, are

    26141, 182981, 392101, 12494921, 40778401, 105971561, 725724821,
    102145892581, 1062982786321, 27598640440321.

Their product is T. Each has order 26140 = 2² × 5 × 1307. For every prime p in the list, the verifier proves primality and checks 2²⁶¹⁴⁰ ≡ 1 modulo p as well as 2^(26140/q) ≠ 1 modulo p for q = 2, 5, 1307. These primes first appear together at exponent 13070 of the sequence 2ⁿ + 1. The Mers Project table supplied the factor candidates. The proof below uses integer checks of the factors and the search bounds. [Mers Project data](https://mers.sourceforge.io/mersenne.html)

## Why only finitely many periods matter

Taking the radical of an overpseudoprime with ten distinct prime factors produces a squarefree overpseudoprime with the same ten primes. Every divisor of the radical is a divisor of the original integer. Conversely, if ten distinct primes all have order d, then the order modulo their product, or modulo the product of any nonempty subset, is d by the Chinese remainder theorem. Thus for any fixed d that occurs for at least ten primes, the cheapest candidate is the product of its ten *smallest* primes.

Every ten-prime product at most T has a factor at most floor(T^(1/10)) = 215,917,875. The verifier sieves all odd primes up to R = 1,000,000,000 and computes their exact orders by reducing the exponent p−1 through its complete prime factorization. A separately written sieve checks that the records include every odd prime through R, in order. It also checks d | p−1, 2ᵈ ≡ 1 and 2^(d/q) ≠ 1 modulo p for every prime q dividing d. This enumeration includes odd and even periods.

In each period group arising from a factor no larger than 215,917,875, retain up to the ten smallest sieved primes. Suppose there are s such primes and their product is P. Every unseen prime exceeds R and is 1 modulo lcm(d,2). List the first 10−s integers in this progression above R that are coprime to 3, 5, 7, 11, 13, 17 and 19. Multiplying those integers by P gives a lower bound on any completion of the group. Discard the group only when that bound exceeds T. This leaves 9,575 groups for the main run.

## Resolving an ordinary period

For each remaining ordinary d, the verifier uses any applicable complete factorization of the order-d part of 2ᵈ−1. To reconstruct that part, start with 2ᵈ−1. For each prime q dividing d, remove every power of every prime shared with 2^(d/q)−1 using repeated GCDs. A prime whose order e properly divides d has e | d/q for at least one such q. Every prime of exact order d survives all the removals. The file factorizations.json supplies 242 short lists. The verifier proves primality, checks exact orders, and divides the reconstructed integer until the quotient is 1. For some other small periods the remainder after removing the sieved primes is prime, or has size less than (R+1)^(10−s). Either observation can rule out enough unseen factors to complete a ten-prime product.

In all other cases search for the least remaining prime explicitly. After s primes with product P have been found in ascending order, any next prime in a completion at most T is at most floor((T/P)^(1/(10−s))). Scan the progression up to that integer inclusively. Divisibility by a smaller prime discards a composite candidate. For even d, every prime of order d satisfies 2^(d/2) ≡ −1. For odd d, it satisfies 2ᵈ ≡ 1. The scanner checks the appropriate necessary congruence, and the driver checks primality and exact order before accepting a hit. After each success update P, s and the search bound. If the interval is exhausted, no qualifying completion exists. If ten primes are found, their product is the minimum for this period. The only qualifying ordinary period is 26140, with product T.

## The single exceptional period

The wider final interval arises at D = 369636. The sieve and inclusive scalar scan through 10¹⁵ find exactly nine order-D primes

    369637, 739273, 1108909, 8131993, 12197989, 20699617,
    137134957, 1149937597, 12770184529.

Write S for their product. Any tenth prime that could compete with T must have p ≤ floor(T/S) = 175,769,141,987,274,288 and p = 369636k + 1. After the prefix through 10¹⁵, the entire remaining range is

    2,705,364,197 ≤ k ≤ 475,519,543,516.

The last possible modulus is 175,769,141,987,080,177. The verifier splits this inclusive range into adjacent blocks. A surviving prime must satisfy 2¹⁸⁴⁸¹⁸ ≡ −1 modulo p. Any hit is checked for primality and exact order. An earlier hit in a smaller block takes precedence over every candidate in a later block. If the complete range yields no new prime of order D, T is the exact global minimum. If it yields a prime, the verifier takes the lesser of T and S times the smallest new prime. The completed final interval yielded 18 congruence hits. Seventeen were composite. The remaining hit, 136345794094532497, was prime and had exact order 123212, which is D/3. Thus zero new order-D primes occur before the cutoff. This proves that T, from order 26140, is the exact global minimum.

## Exact arithmetic in the optional vector scan

The default scalar path uses unsigned integer Montgomery arithmetic with 128-bit products. On the final interval the optional AVX-512 path tests eight odd moduli at a time. Its modular arithmetic uses base B = 2⁵² and Montgomery scale B² = 2¹⁰⁴. All moduli satisfy p < 2⁵⁸ throughout the stated range.

Write x = x₀ + Bx₁ and p = p₀ + Bp₁ with low limbs x₀, p₀ in [0,B). For an input 0 ≤ x < p, compute m = x₀²p₀⁻¹ mod B. The difference x²−mp is then divisible by B. Write

    s = floor(x₀²/B) + 2x₀x₁ − floor(mp₀/B) − mp₁.

Thus (x²−mp)/B = s + Bx₁². Set t = s p₀⁻¹ mod B. A second exact division gives

    (x²−mp−Btp)/B² = x₁² + floor(s/B) − floor(tp₀/B) − tp₁.

The right side is the Montgomery square x²/B² modulo p. Because 0 ≤ m+Bt < B² and x² < pB², the quotient lies strictly between −p and p. Adding p when it is negative gives the canonical residue. Both high limbs are less than 64, so the signed intermediate s lies between −64B and 127B, well inside a signed 64-bit lane. The products entering the 52-bit multiply-add instructions use their exact high and low limbs. Newton iteration computes the inverse of the odd p₀ modulo B.

Exponentiation processes the binary expansion of E = 184818+104. For a prefix v, the lane holds B² × 2^(−v) modulo p. The initial prefix is 90 and its representation is the integer 2¹⁴. Montgomery squaring appends a zero bit. To append a one bit, follow the square by division by two modulo p, adding p first if the residue is odd. At the end the lane holds 2^(−184818) modulo p. Its equivalence to −1 is exactly the required test because −1 is its own inverse modulo every odd p. This argument covers composite moduli too. The driver still verifies every prime hit individually.

## Reproduction

On 64-bit Linux use Python 3.10 or newer, python-flint, a C++17 compiler and GMP development headers. The checker regenerates the sieve in a temporary directory and uses integer arithmetic. From the directory containing this file run

    python -m pip install python-flint
    python verify.py

On a CPU supporting the AVX-512 and IFMA instructions in exceptional_avx512.cpp, with compiler support for OpenMP, the faster final scan is available with

    python verify.py --avx512 --threads 8

The final output prints the exact minimum followed by its common period. A separate implementation used a sieve cutoff of 750,000,000, a simpler product bound, Möbius evaluation of the primitive part, and a different scalar progression scan. It independently eliminated all ordinary competitors and verified the first nine exceptional-order primes through 150,000,000,000,000.
