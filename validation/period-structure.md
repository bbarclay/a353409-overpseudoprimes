# Quadratic character and period

Let p be an odd prime and L divide p−1. The elements of order L form the generators of the unique subgroup of size L in the cyclic group of nonzero residues. Its elements of order L are quadratic residues exactly when L divides (p−1)/2. Indeed, an element is a square if and only if its (p−1)/2 power is 1. Thus an exact order L for base 2 requires that `(p−1)/L` be even exactly when p is 1 or 7 modulo 8.

For a finite sample of primes, this gives a quadratic-character-conditioned null model. A uniformly drawn nonzero residue has order L with probability φ(L)/(p−1). Conditioning on the character of 2 gives probability 2φ(L)/(p−1) when the character is compatible and zero otherwise. The probabilities describe the model for random residues. The fixed base 2 is the measured sample.

The audit used every prime p ≤ 10^8 and every possible order 3 ≤ L ≤ 6000. The expected count includes p = L+1 when that value is prime.

| Class of L | Observed | Unconditioned expectation | Observed / unconditioned | Conditioned expectation | Observed / conditioned |
| --- | ---: | ---: | ---: | ---: | ---: |
| Odd | 2311 | 2447.65 | 0.9442 | 2330.05 | 0.9918 |
| 2 mod 4 | 1321 | 1358.48 | 0.9724 | 1293.10 | 1.0216 |
| 4 mod 8 | 1342 | 675.69 | 1.9861 | 1351.38 | 0.9931 |
| 0 mod 8 | 609 | 667.19 | 0.9128 | 605.37 | 1.0060 |

At each fixed L the possible primes divide the fixed integer 2^L−1, so they form a finite set. Moree studies prime densities when the order is allowed to vary within a residue class. See [On the distribution of the order and index of g mod p over residue classes I](https://arxiv.org/abs/math/0211259).

For comparison, fitting log₁₀(a(k)) = c k² without an intercept over k = 2 through 10 gives c = 0.829214. Its 11-factor extrapolation is 10^100.335. The fit is descriptive and supplies no bound or minimality claim.
