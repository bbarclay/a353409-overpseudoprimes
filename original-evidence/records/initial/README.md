# Where do primes first appear in 2ⁿ + 1?

Starting with 2, the sequence runs 2, 3, 5, 9, 17, 33, 65, … . Write A(n) = 2ⁿ + 1 for n ≥ 0. The initial 1 in the original pattern precedes A(0). A prime counts at exponent n if it divides A(n) and divides no earlier term. For example, A(6) = 65 = 5 × 13. The prime 5 already appeared at n = 2, so only 13 counts at n = 6. Repeated factors count once.

## Three first occurrences

The table covers the family n = 2 modulo 4. We verified every one of its 600 exponents from 2 through 2398. “First appearance” always refers to the full sequence. Each listed exponent is the earliest family member to reach or exceed its threshold, and its count equals the threshold.

| First-appearance primes | First family exponent | Count on smaller factor | Count on larger factor |
| ---: | ---: | ---: | ---: |
| 13 | 1370 | 7 | 6 |
| 14 | 1834 | 7 | 7 |
| 15 | 2246 | 7 | 8 |

The split counts have a simple explanation. Write n = 2m with m odd. Then A(n) factors as (2ᵐ − 2^((m+1)/2) + 1)(2ᵐ + 2^((m+1)/2) + 1). Their difference is a power of two, and both factors are odd, so they are coprime. At the next family exponent, 2402, seven identified first-appearance primes and two coprime composite remainders give a lower bound of eleven. The first family exponent with sixteen or more, if one exists, must be at least 2402.

Across all exponents, the first occurrence of exactly thirteen has 42 remaining candidates. The first is 1147 and the last is 1370, where the count is exactly thirteen. The other 41 exponents have partial factorizations. The JSON and the verifier give the full list. All exponents from 0 through 1146 have exact counts. All 1129 counts through exponent 1128 also agree with the OEIS reference file for A086257.

## The bound at exponent 1147

Here 1147 = 31 × 37. The primes inherited from earlier terms divide A(31) or A(37). Removing those factors and the verified first-appearance prime 305771849 leaves the integer

    C = 3 × (2^1147 + 1) / ((2^31 + 1) × (2^37 + 1) × 305771849).

C is a 317-digit composite, coprime to the removed factors. It is not a perfect power, so it has at least two distinct prime factors. Every prime p dividing C has multiplicative order 2294 for base 2, hence p = 2294k + 1. The search computes the product of all 2294k + 1 for 1 ≤ k ≤ 2^42 modulo C. The greatest common divisor of the residue with C is 1.

Every prime factor of C therefore exceeds B = 10,089,118,696,472,577. Direct exponentiation gives B^19 < C < B^20, so C has at most nineteen prime factors, even counting repetitions. Adding 305771849 gives an inclusive range of three to twenty distinct first-appearance primes. The exact count depends on the factorization of C.

## Reproduce the checks

Use Python 3.10 or newer with SymPy and python-flint. From the extracted directory run

    python -m pip install sympy python-flint
    python verify_counts.py --exponent 1370
    python verify_counts.py
    python search_1147.py 19 --batches 16 --threads 3

The first verification takes one row. The second verifies all 1629 distinct exponents in the file. Of those, 1587 have exact counts, and 42 have composite remainders. It checks each listed prime using FLINT's primality-proving routine, confirms the exact multiplicative order of 2, and reconstructs the entire part of each term containing first-appearance primes. It also verifies that every residual is composite, has at least two distinct prime factors, and is coprime to every other listed factor in its row. All arithmetic uses integers. The programs work offline after dependencies are installed.

The last command reproduces the full trial-factor cutoff. Allow several gigabytes of memory. It multiplies consecutive candidates in blocks using fast polynomial interpolation, checks small instances against direct products, and checks three blocks in each batch by direct multiplication. The full run took about 191 seconds on the machine used in this investigation. The exact modular product is in search_1147_result.txt. A quick test with a smaller cutoff is available with python search_1147.py 8 --batches 3.

## Data and credit

The underlying sequence and the question about first-appearance primes have published OEIS entries. The numerical first occurrences in the every-fourth family were derived from public factorization records. These checks establish the finite claims in this report. Publication priority for the calculated milestones is undetermined.

- [OEIS A000051, the original sequence beginning with 2](https://oeis.org/A000051)
- [OEIS A086257, the count at each exponent](https://oeis.org/A086257) and [its numerical table](https://oeis.org/A086257/b086257.txt)
- [OEIS A086258, the first exponent with each exact count](https://oeis.org/A086258)
- [Cunningham Project, November 2026 factor tables](https://homes.cerias.purdue.edu/~ssw/cun/pmain1126.txt) and [subsequent factor reports](https://homes.cerias.purdue.edu/~ssw/cun/page150.txt)
- [NFS@Home contributor report](https://escatter11.fullerton.edu/nfs/pastebin/R9VQppzr) and [FactorDB](https://factordb.com/)
- [Bostan, Gaudry and Schost, fast product evaluation and integer factorization](https://doi.org/10.1137/S0097539704443793)
