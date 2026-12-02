# Smallest base-2 overpseudoprimes with 8, 9 and 10 prime factors (OEIS A353409)

Proposed exact values for three terms of [OEIS A353409](https://oeis.org/A353409), "Smallest overpseudoprime to base 2 with n distinct prime factors", with a computational proof of minimality and the evidence behind it.

Status: **proposed, not yet externally verified.** The computation was run twice with separately written code and the two runs agree. Corrections are welcome via issues.

## Results

| n | a(n) | Digits | Period |
|---|---|---|---|
| 8 | 98117433931341406381352476618801951316878459720486433149 | 56 | 369636 |
| 9 | 1252977736815195675988249271013258909221812482895905512953752551821 | 67 | 369636 |
| 10 | 220234821729163723760451202150015761392848131842422766258893226606689972831789742141 | 84 | 26140 |

- a(8) and a(9) equal the upper bounds listed in the OEIS entry as of 2026-12-02.
- a(10) = 26141 x 182981 x 392101 x 12494921 x 40778401 x 105971561 x 725724821 x 102145892581 x 1062982786321 x 27598640440321. Every factor has multiplicative order of 2 equal to 26140.
- The winning periods for n = 2..9 are 11, 52, 92, 1076, 397, 1572, 369636, 369636. Each is a prime, 4p or 12p. The period for n = 10 is 26140 = 4 x 5 x 1307, which is none of these, so that period restriction fails at n = 10.

## Quick check (seconds)

```bash
pip install sympy
python verify.py
```

This confirms the factorizations, primality, the common period and the overpseudoprime property. It does not prove minimality. For that, see `ledger/`.

## Upper bounds for n = 11, 12, 13

Valid overpseudoprimes with 11, 12 and 13 prime factors (107, 141 and 178 digits; periods 4658, 26196, 4658) are listed with their factors in `original-evidence/arithmetic/larger_witnesses.json`. They are upper bounds only and are not claimed to be minimal.

## Why these are minimal

A base-2 overpseudoprime is an odd composite whose divisors greater than 1 all have the same multiplicative order of 2, the period L. Every prime of period L is 1 mod L and divides the cyclotomic value Phi_L(2).

1. Any product of n primes that is at most the candidate N has a prime at most N^(1/n). So a smaller candidate has the period of some prime below that cutoff.
2. Enumerate every odd prime below 10^9 with its exact order of 2.
3. For each period, bound the smallest possible n-prime product from below using its known primes and the smallest admissible values of the progression L k + 1 above 10^9. Discard periods whose bound exceeds N.
4. Resolve the survivors: search the progression upward until the bound exceeds N, and for small periods use the size of the remaining cofactor of Phi_L(2) or its complete factorization.
5. Period 369636 has nine primes below 10^15. A tenth would have to be at most N divided by their product, 175769141987274288. A direct scan of that interval finds none.

Counts of periods examined: 630,861 for n = 8; 1,330,286 for n = 9; 11,432,412 for n = 10. The same pipeline reproduces the published a(5), a(6) and a(7).

## Contents

| Path | What it is |
|---|---|
| `verify.py` | Quick validity check of the three values |
| `original-evidence/` | The original proof archive, extracted, plus the ZIP itself. Start with `AUDIT.md` and `REPRODUCE.md` there. ZIP SHA-256: `6bf006600226d1056634558d67cb07c84a57427038c2a6e2ed38e0879221d846` |
| `independent-rerun/` | A second implementation written separately, with its outputs. See the README in that folder |
| `ledger/` | Exact-integer minimality ledgers for n = 8, 9, 10 and a one-second checker |

## Rigor notes and known limitations

- **Primality.** Every prime below 2^64 is certified by deterministic Miller-Rabin with the first 12 prime bases (valid below 3.18 x 10^23, Sorenson and Webster). Every larger factor used in a complete factorization (periods 397, 828, 1076, 1228, 1572, 2388; factors up to 112 digits) is proven prime with PARI/GP 2.15.4 `isprime`, which returns only proven results. See `independent-rerun/certs.py` and `certificates.json`. Standalone primality certificates (e.g. Primo or PARI `primecert`) are not yet included.
- **Survivor accounting for n = 10.** 9,628 periods survive the lower bound. 9,622 go to the resolver: 9,422 eliminated by the bound, 198 by cofactor size, 1 reaches ten primes (26140), 1 is left to its factorization (2388). The other 6 are handled directly: 397, 828, 1076, 1228, 1572 by complete factorization and 369636 by the dedicated scan.
- **Exact arithmetic.** Every elimination decision has been redone with exact integers, and each surviving period has one terminal record in `ledger/`. `ledger/check_ledger.py` verifies all records in about a second. The exact run reproduces the earlier floating-point run decision for decision (same 9,628 survivors; 9,422 / 198 / 1 split).
- **Squarefree.** A repeated prime factor would need a Wieferich prime and would only give a larger number.
- **External review.** None yet. The original archive and this rerun agree, but both were produced for the same author.

## Use of AI tools

The search, the code and the checking were carried out with heavy use of AI assistants (OpenAI ChatGPT for the original investigation and archive, Anthropic Claude for the independent rerun). The author directed the work and is responsible for the claims.

## License

Code: MIT (see `LICENSE`). Data and text: CC BY 4.0. Files under `original-evidence/sources/` are copies of third-party reference material and remain under their own terms.

## Author

Brandon Barclay
