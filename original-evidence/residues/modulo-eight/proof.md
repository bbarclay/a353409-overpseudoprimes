# Two new primes with the same remainder

Let A(n) = 2ⁿ + 1, and call a prime new at n if it divides A(n) and no earlier A(j), 0 ≤ j < n. For an odd prime p this condition is equivalent to ordₚ(2) = 2n. Here ordₚ(2) is the smallest positive t such that 2ᵗ ≡ 1 (mod p).

**Result.** For every prime q ≥ 5, A(18q) has at least two distinct new prime factors that are both 5 modulo 8. More broadly, the set of exponents with two such primes has lower asymptotic density at least 1/(6π²), about 1.689%. This is a proved lower bound on the fraction of all exponents. The exact fraction can be larger.

## Two coprime factors

Write n = 2m with m odd. Put z = 1+i, let N(w) = w times its complex conjugate, and denote the m-th cyclotomic polynomial by Φₘ. Define the positive integers

    U(m) = N(Φₘ(z)),     V(m) = N(Φₘ(−z)).

For odd m > 1 the identities Φₘ(X)Φₘ(−X) = Φₘ(X²) and Φₘ(−X) = Φ₂ₘ(X) give

    U(m)V(m) = N(Φₘ(2i)) = Φₘ(−4) = Φ₂ₘ(4) = Φ₄ₘ(2).

For m = 1 one checks directly that U(1) = 1 and V(1) = 5. Each of U(m), V(m) divides the corresponding N(zᵐ − 1) or N(zᵐ + 1). These two odd integers are 2ᵐ + 1 ± 2^((m+1)/2), in one order or the other. Their difference is a power of 2. Consequently gcd(U(m),V(m)) = 1. Every prime factor of either is 1 or 5 modulo 8, since it divides (2ᵐ)² + 1.

## The exact residue classification

A squarefree positive integer is divisible by no square of a prime. For every positive odd m, the unordered pair of residues of U(m) and V(m) modulo 8 obeys this table.

| Condition on m | Pair of residues |
| --- | --- |
| m is squarefree | 1 and 5 |
| m = 9r, where r is squarefree and coprime to 6 | 5 and 5 |
| Every other odd m | 1 and 1 |

To see this, evaluate the cyclotomic product Φₘ(w) = ∏(wᵈ − 1)^μ(m/d) over the divisors d of m, then take norms. The Möbius function μ vanishes on nonsquarefree integers and equals ±1 on squarefree integers. For odd d ≥ 5, both norms N((±z)ᵈ − 1) equal 1 modulo 8, since 2ᵈ and 2^((d+1)/2) are multiples of 8. At d = 1 the two residues are 1 and 5. At d = 3 they are 5 and 5, since the norms there are 13 and 5. The inverse of 5 modulo 8 is 5. Therefore exactly one half is 5 if μ(m) is nonzero. When μ(m) is zero, both halves are 5 precisely when 3 divides m and μ(m/3) is nonzero. This is exactly the second row.

For m = 9r in the second row, each half has an odd number of prime factors congruent to 5 modulo 8 when counted with multiplicity. Their coprimality supplies two distinct primes. It remains to identify when the primes can have appeared earlier.

## Removing earlier primes and proving the density

Use the standard cyclotomic order criterion. For an odd prime p dividing Φₖ(2), either ordₚ(2) = k or k = ordₚ(2) × pʲ for some positive integer j. Here k = 4m = 36r. The prime 3 cannot divide Φ₄ₘ(2), because it cannot divide (2ᵐ)² + 1. Any earlier prime in either half must thus divide the squarefree r, and the criterion forces

    r = p × ordₚ(2) / 36.

Each possible p determines at most one exceptional r. Among positive r ≤ Y satisfying the second row, there are at most π(Y) such r because p divides r. Since π(Y) = o(Y), discarding all exceptional r removes a set of density zero. This count allows that some discarded r may still supply two new primes.

The density of squarefree r coprime to 6 is

    (1 − 1/2)(1 − 1/3) × ∏ over p≥5 prime (1 − 1/p²) = 3/π².

This is the usual Euler product for squarefreeness with the local conditions at 2 and 3 replaced by coprimality. Multiplying the indices by 18 yields a set of exponents of density 1/(6π²). At every retained exponent the two 5-modulo-8 primes first appear. This proves the stated lower bound. Moreover, any prime 5 modulo 8 can first appear only at an exponent 2 modulo 4, since 2 is a quadratic nonresidue at such a prime and p−1 is a multiple of 4 with an odd quotient.

## The prime-index family, including the two exceptions

Set r = q for a prime q ≥ 5. An earlier prime in these halves would have to be q itself with ord_q(2) = 36. Therefore it divides Φ₃₆(2) = 4033 = 37 × 109. The residue classification proves the prime-index result immediately away from q = 37 and q = 109. For those two exponents the following explicit witnesses complete the proof.

| Exponent | Two distinct primes 5 modulo 8 | Exact multiplicative order for both |
| ---: | --- | ---: |
| 666 = 18 × 37 | 13,441,213 and 449,818,591,141 | 1332 |
| 1962 = 18 × 109 | 17,951,056,093 and 49,346,313,013 | 3924 |

The accompanying program proves primality for these witnesses by trial division and checks exact orders by modular exponentiation. It also tests the complete residue classification for every odd m ≤ 9999 by building the two integers and their cyclotomic product. The program runs with standard Python 3.9 or later. Use python residue_check.py.

## Relationship to prior work

Aurifeuillean factors and the existence of distinct primitive primes on the two sides have a substantial literature. Alpöge and coauthors give the base-2 existence statements in Theorem 3.4 and Corollary 3.5. Our argument specifies the residue of two rational prime factors simultaneously and gives an explicit lower density for the exponents where that happens. We did not find these particular statements in the sources checked. Establishing publication priority would require a broader review.

- [Alpöge, Katz, Navarro, O’Brien and Tiep, Local systems and Suzuki groups](https://web.math.princeton.edu/~nmk/suz.pdf)
- [Allombert and Belabas, Practical Aurifeuillian factorization](https://jtnb.centre-mersenne.org/articles/10.5802/jtnb.641/)
- [Murata and Pomerance, On the largest prime factor of a Mersenne number, Lemma 1](https://math.dartmouth.edu/~carlp/PDF/murata4.pdf)
- [OEIS A250197](https://oeis.org/A250197) and [A250198](https://oeis.org/A250198), on primes among these two cyclotomic factors
