# Prime residues in the first appearances of 2ⁿ + 1

A prime first appears at n when it divides 2ⁿ + 1 and no earlier term. For an odd prime p this is equivalent to ordₚ(2) = 2n. The results below concern odd m and exponents n = 2m. For a positive integer m, rad(m) is the product of its distinct prime divisors, with rad(1) = 1. For positive even h, v₂(h) counts the factors of 2 in h. Set v₂(0) = ∞.

## The two factors and their prime divisors

Use z = 1+i, the Gaussian norm N(w) = w times its conjugate, and the cyclotomic polynomial Φₘ. Let U = N(Φₘ(z)), V = N(Φₘ(−z)). For odd m the product UV is Φ₄ₘ(2). This follows by using Φₘ(X)Φₘ(−X) = Φₘ(X²) and Φₘ(−X) = Φ₂ₘ(X) twice for m > 1. Check m = 1 directly. U and V divide the two integers 2ᵐ + 1 ± 2^((m+1)/2). They are coprime because those integers are odd and differ by a power of 2. Every prime divisor is 1 modulo 4, since these factors divide (2ᵐ)² + 1.

Write F(d) = N(zᵈ − 1) and G(d) = N((−z)ᵈ − 1) for odd d. Then U is the product, over d dividing m, of F(d) raised to μ(m/d), and V is given by the identical expression with G. This follows from Möbius inversion of the cyclotomic factorization. The unordered pair F(d), G(d) is 2ᵈ + 1 ± 2^((d+1)/2). In their original order the four initial values are F(1) = 1, G(1) = 5, F(3) = 13, G(3) = 5.

## An exact power of two for every index

**Theorem 1.** For every nonsquarefree odd m, put s=m/rad(m). Then

    v₂(U−1) = v₂(V−1) = (s+1)/2.

For odd squarefree m, let p be its smallest prime factor other than 3. The unordered pair of valuations is

    {v₂(U−1), v₂(V−1)} = {2, (p+1)/2}.

When m=1 or 3, take the second value to be infinity.

**Proof.** Whenever d≥3 is odd, F(d)−1 and G(d)−1 each have exact 2-adic valuation (d+1)/2. This follows directly from the two terms 2ᵈ ± 2^((d+1)/2). For an odd integer h, its inverse modulo any sufficiently high power of two has the same valuation of h⁻¹−1 as h−1. In a product of odd factors, if exactly one has the least valuation of its difference from one, the entire product has that valuation.

For nonsquarefree m the smallest d with μ(m/d) ≠ 0 is s≥3. The previous observations finish this case. Suppose m is squarefree. In U the factor F(1)=1 has no effect. In V the factor G(1)=5 contributes valuation 2. If 3 does not divide m, all d>1 have d≥5, and the least one is the prime p. If 3 divides m, F(3)=13 contributes valuation 2 to U. The two factors G(1)=G(3)=5 cancel exactly in V because μ(m) and μ(m/3) have opposite signs. The next possible divisor is the smallest prime divisor other than 3. This gives the statement, including the empty remaining products at m=1,3.

## Consequences modulo 16 and all higher powers of two

If both U and V differ from 1 modulo 2ᵏ, each has a prime factor differing from 1 modulo 2ᵏ, and their coprimality makes those primes distinct. For k=4, Theorem 1 says exactly which odd indices certify that conclusion. They are the squarefree multiples of 5, and the nonsquarefree m with m/rad(m) in {3,5}. Those possibilities are disjoint.

The standard cyclotomic order criterion says that a prime p dividing Φ₄ₘ(2) either has order 4m, or satisfies 4m = pʲ ordₚ(2) for some j≥1. In the latter case p divides m and j=vₚ(m), since ordₚ(2) divides p−1. For fixed k one considers only squarefree m and indices for which s=m/rad(m)<2k−1. Hence j is bounded solely in terms of k. For each p and j the equation determines at most one m. The count of exceptional m≤X is therefore bounded by a constant depending on k times π(X). This has density zero. Away from these indices, the prime factors just obtained are new at exponent n=2m.

**Theorem 2.** For any integer k≥3, put M=2k−1. The lower asymptotic density of all positive exponents n introducing at least two distinct primes different from 1 modulo 2ᵏ is at least

    Dₖ = (2/π²) × [1 − ∏_{5≤p<M} p/(p+1)
          + ∑_{3≤s<M, s odd} 1/(s × ∏_{p|s}(p+1))].

All p in the formula are primes. This is the exact natural density of the exponents picked out by the two half-residues. Some further exponents can also satisfy the prime condition.

To prove the formula, the odd squarefree integers m have density 4/π². Among them, divisibility by a fixed odd prime p has conditional frequency 1/(p+1), and these restrictions multiply over a finite list of primes by the Euler product. For squarefree m the criterion is divisibility by at least one prime p with 5≤p<M. The mapping n=2m gives the first term. For nonsquarefree m with s=m/rad(m), write m=s rad(s)r uniquely, where r is squarefree and coprime to 2s. Conversely every such r gives the required s. The density of these exponents is 2/(π²s × ∏_{p|s}(p+1)). Summing over eligible s gives the second term.

| Modulus | Lower density among all exponents | Meaning |
| ---: | --- | --- |
| 8 | 1/(6π²), about 1.689% | At least two fresh primes equal 5 modulo 8 |
| 16 | 17/(30π²), about 5.742% | At least two fresh primes lie in {5,9,13} modulo 16 |
| 32 | 227/(280π²), about 8.214% | At least two fresh primes differ from 1 modulo 32 |

The product over primes in the squarefree term tends to zero by divergence of the sum of reciprocal primes. For the second term, the sum with s=1 included tends to the product over odd primes of (1 + 1/(p²−1)) = π²/8. Consequently Dₖ tends to 1/4, the density of all exponents congruent to 2 modulo 4. This limit takes k to infinity after defining each fixed-modulus density.

## An infinite family with two first appearances congruent to 5 modulo 12

**Theorem 3.** If q>5 is prime, q is 5 or 7 modulo 8, and a≥1 is any integer, 2^(2qᵃ)+1 has at least two distinct first-appearance prime divisors that are 5 modulo 12.

For odd d, F(d) ≡ χ(d) (mod 3), where χ(d)=1 for d≡1,3 modulo 8 and χ(d)=−1 for d≡5,7 modulo 8; also G(d) ≡ −χ(d) (mod 3). This follows directly by substituting the four possible residues of d into F(d)=2ᵈ+1−2^((d+1)/2) sign(cos(πd/4)). The function χ is the completely multiplicative quadratic character (−2/d). For m=qᵃ the two Möbius products are the ratios of the raw norms at q^a and q^(a−1). Modulo 3 both ratios equal χ(q)=−1. A factor congruent to −1 modulo 3 has a prime divisor congruent to −1 modulo 3. Every prime in either half is also 1 modulo 4. The simultaneous condition is precisely 5 modulo 12. The halves give distinct primes. An inherited prime would have to be q with ord_q(2)=4, hence divide Φ₄(2)=5. This contradicts q>5.

More generally, for odd m>1, U and V are always equal modulo 3, and their common residue is −1 exactly when m=qᵃ for a prime q=5 or 7 modulo 8. In the Möbius product the sign from G cancels because ∑_{d|m}μ(m/d)=0. The remaining product of χ(d)^μ(m/d) equals χ(∏_{d|m}d^μ(m/d)). The positive rational inside the character equals q if m is a positive power of q and equals 1 when m has at least two distinct prime divisors, as may be seen by summing prime valuations.

At exponent 14 the two new primes are 29 and 113. At 98=2×7², two such primes are 197 and 4,981,857,697,937. The exclusion of q=5 matters already at a=1, since 2¹⁰+1 = 5²×41 and only 41 first appears there.

## Verification and prior work

Run python verify.py. It constructs both exact integers via divisor recursion, and checks the two valuation laws and the mod-3 classification at every odd m through 4999. It also proves primality and exact orders for the three examples, using trial division and modular exponentiation. The proofs above apply for all odd m.

Aurifeuillean halves and primitive divisors in the two halves have a substantial existing literature. A focused search found no exact match for these valuation, density, or class-5-modulo-12 statements. That search does not establish publication priority. The arguments are elementary deductions from the classical factorization and exact order criterion.

- [Allombert and Belabas, Practical Aurifeuillian factorization](https://jtnb.centre-mersenne.org/articles/10.5802/jtnb.641/)
- [Alpöge, Katz, Navarro, O’Brien and Tiep, Local systems and Suzuki groups, Theorem 3.4 and Corollary 3.5](https://web.math.princeton.edu/~nmk/suz.pdf)
- [Murata and Pomerance, On the largest prime factor of a Mersenne number, Lemma 1](https://math.dartmouth.edu/~carlp/PDF/murata4.pdf)

- [Berrizbeitia and Iskra, Gaussian Mersenne and Eisenstein Mersenne primes](https://www.ams.org/mcom/2010-79-271/S0025-5718-10-02324-0/S0025-5718-10-02324-0.pdf)
