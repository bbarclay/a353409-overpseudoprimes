# Audit of the ten-prime minimum in the doubling sequence

**November 28, 2026.** The computational result concerns OEIS A353409 at index 10. The minimum is

```text
220234821729163723760451202150015761392848131842422766258893226606689972831789742141
```

It is the least base-2 overpseudoprime with ten distinct prime divisors. Those ten primes first divide the same term of the sequence A(n) = 2ⁿ + 1 at exponent 13,070. This gives the smallest product of any ten distinct primes with a common first appearance in this sequence. The original 1 in the pattern precedes A(0) = 2. The result has a reproducible computer-assisted proof. I found no earlier public determination of its minimality. External replication and historical priority are separate, outstanding questions. [A000051](https://oeis.org/A000051) · [A353409, dated official source record](https://github.com/oeis/oeisdata/blob/1adc65f9f1fda16f4c380b63a2d49e283518ee11/seq/A353/A353409.seq)

## What the minimum means

| Question | Verified answer |
| --- | --- |
| At what exponent do ten primes first make a simultaneous first appearance? | 538. Its term introduces exactly ten. All earlier terms introduce fewer. |
| At what exponent do the ten with the smallest possible product first appear? | 13,070. Each of these ten has base-2 period 26,140. |
| How many primes first appear in the term at exponent 13,070? | At least 15. Eleven are identified in an existing factor archive. Two coprime composite remainders each contribute at least two more. The exact total is unresolved here. |
| Where did the older 162-digit upper bound come from? | It equals (2⁵³⁸ + 1)/5, the product of the ten primes at the earliest qualifying exponent. I verified all ten prime factors and their period of 1,076. The ratio of this bound to the new minimum is approximately 8.1711 × 10⁷⁷. |

For an odd prime p, a first appearance at A(n) is equivalent to the multiplicative order of 2 modulo p being exactly 2n. The OEIS minimum allows odd periods as well. Its minimum for two primes, 2047 = 23 × 89, has odd period 11, so neither prime ever appears in A(n). At index 10 the global winning period is even, proving both minimum statements above. The earlier-exponent question has its own established sequence. [OEIS A086257](https://oeis.org/A086257) · [OEIS A086258](https://oeis.org/A086258) · [Shevelev et al., 2012](https://cs.uwaterloo.ca/journals/JIS/VOL15/Castillo/castillo2.html)

## The global search and its reproduction

The minimum at a given period is squarefree. Taking the product of the distinct prime divisors of any qualifying integer preserves the common-period property and can only decrease the product. Conversely, by the Chinese remainder theorem, every divisor greater than one of a product of distinct primes of common period d also has period d. For each d one therefore needs only its ten smallest primes.

Call the proposed minimum T. Every ten-prime product at most T has a prime factor at most 215,917,875, the exact integer tenth root. The main computation surveyed all odd primes to one billion to get a longer initial list of primes for every relevant period. It grouped them by exact order and imposed rigorous lower bounds on the cost of completing each group. It searched for the next prime only up to the floor of (T/P)^(1/r), where P is the product already selected and r the number of primes still needed.

| Computation | Result in the fresh audit |
| --- | --- |
| Regenerate prime stream and independently verify every prime and exact order | 50,847,533 odd primes through one billion |
| Group and bound all possible periods | 11,432,412 represented at the tenth-root cutoff. 9,575 survive pruning |
| Ordinary periods | 9,574 resolved. 242 by complete factorizations, 219 by remainder bounds and 9,113 by progression searches. Only period 26,140 attains T |
| Second implementation with a different pruning rule | Used primes through 750 million, retained 19,138 groups and reproduced the same ordinary winner. The input stream is shared and independently checked |
| Exceptional period 369,636 | Its smallest nine primes are the only ones through 10¹⁵. Any competing tenth prime must be at most 175,769,141,987,274,288 |
| Complete upper interval | 473 contiguous blocks, ending at multiplier 475,519,543,516. All 76,523,096,733 survivor tests were reproduced with a different integer modular-arithmetic kernel, and every block's count and every preliminary hit agreed |
| Classification of all 18 preliminary hits | 17 composites. The remaining prime, 136,345,794,094,532,497, has period 123,212, exactly one-third of the required period |
| Independent scalar challenge | Ordinary forward modular exponentiation checked 47,304,635 residues from windows spread across every block, all 18 hits and nine known primes. All agreed |

The original upper scan uses Montgomery scale 2¹⁰⁴. The new full scan uses scale 2⁶⁰ with a different integer reduction. They share the small-prime sieve and progression layout. A separately implemented sieve was compared at windows in every block. The large computations are internal replications. No independent third party has reviewed them as part of this investigation.

## Public record and the conjecture

The official OEIS revision dated November 27 records exact values through index 7 and upper bounds at indices 8 and 9. The attached program, dated November 26, 2026, already gives the common-period minimization argument and its driver runs indices 2 through 7. Credit for this general approach belongs in the prior work. Suteu's September 2022 repository gives the 162-digit upper bound at index 10. The Mers Project file lowM.txt lists the eleven period-26,140 factors checked in this audit. Its archive member carries an October 6, 2023 timestamp. The ten winning prime factors were already public. [Official OEIS revision](https://github.com/oeis/oeisdata/blob/1adc65f9f1fda16f4c380b63a2d49e283518ee11/seq/A353/A353409.seq) · [Attached program](https://oeis.org/A353409/a353409.pl.txt) · [Suteu's upper-bound code](https://github.com/trizen/experimental-projects/blob/375c48c0ee35c88a4f8c7632d161ad4fcd0582ec/pseudoprimes/programs/overpseudoprimes_with_n_factors_cached.pl) · [Mers Project](https://mers.sourceforge.io/mersenne.html)

An earlier Suteu search program explicitly calls the possible period forms p, 4p and 12p a conjecture, where p is prime. I recomputed the minima at indices 2 through 9 and verified their periods. In index order these are 11, 52, 92, 1076, 397, 1572, 369636 and 369636. Each satisfies the proposed restriction. At index 10, the exact minimum has period 26,140 = 4 × 5 × 1307. This period is composite, its quarter is composite, and 12 does not divide it. Index 10 is the first counterexample in the sequence's domain starting at index 2. The November 2026 program searches unrestricted periods. The counterexample concerns the earlier code comment. [Suteu's conjecture and filter, May 2022](https://github.com/trizen/experimental-projects/blob/41655300f676c8f89ad75e72e7a3000162e4ea99/oeis-research/Daniel%20Suteu/Smallest%20overpseudoprime%20to%20base%202%20%28A141232%29%20with%20n%20distinct%20prime%20factors/upper-bounds.sf) · [November 2026 program](https://oeis.org/A353409/a353409.pl.txt)

The exact decimal value was absent from the November 28 OEIS bulk numerical export and from all 16 eligible files in Suteu's experimental-projects repository whose paths contained overpseudoprim, Midy or A353409. The repository's own results table for this problem stops at index 7. I also searched for the minimum by description and alternative terminology. These checks support the wording **apparently previously unreported exact minimum**. They cannot rule out other computations, unpublished work, or differently worded material. A factor table containing the ingredients establishes prior knowledge of the factors and does not decide global minimality. [OEIS download description](https://oeis.org/wiki/Download) · [Public repository](https://github.com/trizen/experimental-projects)

## Other claims

| Claim | Audit result |
| --- | --- |
| Earliest exponents introducing at least 13, 14 or 15 new primes within n ≡ 2 mod 4 | 1370, 1834 and 2246 respectively. At each, the count equals the threshold. The 600 family exponents from 2 through 2398 have exact counts |
| At least 16 new primes | Verified separately at 5402 and 13098. The two coprime halves at 5402 contribute at least 9 and 7. At 13098 they contribute at least 10 and 6 |
| Earliest exponent in that family to introduce 16 or more | Lies in [2402, 5402]. Of the 751 family exponents in this interval, 82 have certified counts at most 14. At most 669 can still be the first |
| Earliest exponent over all n introducing exactly 13 | At most 42 possibilities from 1147 through 1370. The count is exactly 13 at 1370. The earliest remains open in this work |
| Exponent 1147 | The full product test through 2⁴² candidate multipliers gives gcd 1. The exact count is between 3 and 20 inclusive. The 317-digit cofactor has no prime factor at or below 10,089,118,696,472,577 |
| Counts ledger | All 1,629 rows reconstructed, including 1,587 exact counts. All 1,129 figures in the published A086257 reference table through exponent 1128 agree |
| Larger products | The 107-digit, 141-digit and 178-digit witnesses for eleven, twelve and thirteen factors respectively verify as upper bounds. The audit establishes no minimum for those factor counts |
| Infinite congruence families | The proofs hold for two new primes each 5 mod 12 at n = 2qᵃ when q > 5 is prime, q ≡ 5 or 7 mod 8 and a ≥ 1. The earlier family n = 18q for primes q ≥ 5 gives two primes each 5 mod 8 |
| Density claims | Lower densities across all positive exponents of at least 1/(6π²), 17/(30π²) and 227/(280π²) for two new primes differing from 1 modulo 8, 16 and 32 respectively. Numerically these are 1.688686%, 5.741534% and 8.214253%. At modulus 8 the constructed primes are both 5 mod 8 |
| Supporting identities | A separate implementation checked the modulo-3 and 2-adic predictions at every odd m through 200,001 with 128-bit 2-adic precision, and directly evaluated complete Gaussian cyclotomic norms for every odd m through 511. The general claims follow from the written proofs |

The exact density formula in the residue proof applies to the specified sufficient condition on two auxiliary factors. Its values are lower bounds for the full prime phenomena. The broader existence of two primitive primes for odd m > 5 in 2^(2m) + 1 was already proved. The specified residue classes and densities are the refinements for which I found no earlier explicit statement. [Grechkoseeva, corrected paper](https://arxiv.org/abs/2504.04729) · [Alpöge et al., Theorem 3.4](https://web.math.princeton.edu/~nmk/suz.pdf) · [OEIS A086257](https://oeis.org/A086257)
