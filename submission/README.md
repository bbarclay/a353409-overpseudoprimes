# A353409 proposed extension

**Status on December 11, 2026.** The proposed extension is in the OEIS draft discussion. The [live OEIS entry](https://oeis.org/A353409) lists exact terms through a(7), with Daniel Suteu’s upper bounds for a(8) and a(9).

**Scope for editorial review.** The proposed exact terms are a(8), a(9) and a(10), supported by a computational minimality argument. The result for a(11) is an upper bound. Daniel Suteu reported independently reproducing all three values. [OEIS discussion](https://oeis.org/draft/A353409) The [Lean checks](../formal/README.md) verify the witnesses, mathematical reduction, terminal ledger arithmetic, exceptional interval and all reported scalar hits. Exhaustiveness of the underlying searches remains a premise of the formal conclusion.

## Files and links

- The [proposed b-file](b353409.txt) has indices 2 through 10. Its prefix agrees with the live OEIS b-file, which is currently synthesized from the entry. The three proposed values agree with the published computation.
- [GitHub Pages write-up](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html) gives the argument, evidence links and replay commands.
- [Zenodo DOI 10.5281/zenodo.24884025](https://doi.org/10.5281/zenodo.24884025) identifies the frozen v1.0.0 evidence release. The write-up links the later [full-power scalar replay](https://github.com/bbarclay/a353409-overpseudoprimes/blob/69972e6e83e33c9bac51e0de7671436f3a79ef31/validation/runs/2026-12-05-scalar.tsv) and [portable C++ replay](../validation/runs/2026-12-05-portable.tsv).

The [referee guide](../validation/REFEREE.md) gives the shortest routes for checking the witnesses and replaying the searches.

## Entry fields

| Field | Proposed handling |
| --- | --- |
| DATA | Keep the published prefix through a(7) in the initial review. Use the proposed b-file to carry all three long terms. If the editors want the display extended, the comma-and-space form through a(9) fits the usual approximately 260-character guideline. |
| LINKS | Use one bibliographic entry for Brandon Barclay’s December 5, 2026 computation note on GitHub Pages. Include DOI 10.5281/zenodo.24884025 in that reference. Use the supporting-file upload for the b-file. |
| COMMENTS | Preserve the existing comments, including Suteu’s upper bounds, for initial review. In your own wording, add the verified a(11) upper bound below if appropriate. |
| EXTENSIONS | Record a(8) through a(10) as the proposed computational extension, credited to Brandon Barclay, using the actual submission date. Preserve the earlier extension credit to Daniel Suteu. |
| OFFSET | Keep 2,1. |

The [OEIS Style Sheet](https://oeis.org/wiki/Style_Sheet#Data) explains the display convention, and the [b-file guide](https://oeis.org/SubmitB.html) gives the upload format. The [OEIS AI policy](https://oeis.org/wiki/Use_of_AI_for_OEIS_Submissions_is_Forbidden) calls for human responsibility and verification and for human-written comments and editorial replies. The write-up discloses the AI assistance used in the project.

## Prior work at a(10)

Daniel Suteu’s 2022 search log gives the 162-digit upper bound (2^538 + 1)/5 for a(10). It is the product of ten distinct primes of common order 1076. The verified 84-digit witness gives a tighter upper bound by a factor of about 8.17 × 10^77. The candidate’s ten prime factors were already listed in the Mers Project tables. [Suteu’s 2022 search log](https://github.com/trizen/experimental-projects/blob/375c48c0ee35c88a4f8c7632d161ad4fcd0582ec/pseudoprimes/programs/overpseudoprimes_with_n_factors_cached.pl#L89-L95) · [Arithmetic verification](https://github.com/bbarclay/a353409-overpseudoprimes/blob/v1.0.0/original-evidence/arithmetic/verify_claims.py) · [Factor-table provenance](https://github.com/bbarclay/a353409-overpseudoprimes/blob/v1.0.0/original-evidence/AUDIT.md#public-record-and-the-conjecture)

Suteu’s early code conjectured that the common order of a minimum was p, 4p or 12p for a prime p. The 84-digit candidate has order 26140 = 4 × 5 × 1307, which lies outside those forms. Confirmation of minimality would give a counterexample at a(10). His later OEIS program searches unrestricted orders. [Early conjecture and filter](https://github.com/trizen/experimental-projects/blob/41655300f676c8f89ad75e72e7a3000162e4ea99/oeis-research/Daniel%20Suteu/Smallest%20overpseudoprime%20to%20base%202%20%28A141232%29%20with%20n%20distinct%20prime%20factors/upper-bounds.sf#L38-L47) · [Later OEIS program](https://oeis.org/A353409/a353409.pl.txt) · [Write-up discussion](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html#suteu-bound)

## Verified bound for a(11)

```text
a(11) <= 1980367255268696023890985170477036376010196497174340597352921327107076744239219022325550919892580126159029
```

This is the product of eleven distinct verified primes, each of order 10628204 for base 2. The [witness file](https://github.com/bbarclay/a353409-overpseudoprimes/blob/v1.0.0/validation/additional-witnesses.json) lists all eleven factors.

## Facts for the editor discussion

- The prime factors of a(8) and a(9) have common order 369636. Both proposed values equal Suteu’s published bounds. The factors of a(10) have common order 26140.
- A qualifying minimum with k distinct prime factors is squarefree. Within one order class, the smallest k primes yield the least product. Any product at most the proposed value has a smallest prime no larger than its integer k-th root.
- The checked sieve and exact integer bounds leave 87, 130 and 9,628 order classes for k = 8, 9 and 10. The exact-integer replay regenerated the published survivor lists and ledgers. Deterministic primality checks and saved PARI ECPP certificates support the factor checks.
- For k = 10, the product of the nine known primes of order 369636 gives an inclusive cutoff of 175769141987274288 for a possible tenth prime. The follow-up scalar and Metal runs agreed on 26 preliminary hits over the progression above the one-billion sieve bound. Exactly two of those hits are primes of order 369636, both already in the nine-prime list. The fresh portable C++ run covered the same full interval with the half-power test and matched all 473 archived upper blocks. It recovered the same two known primes above the sieve bound.
- The witness checks establish that the proposed products qualify. The minimality argument also depends on the completeness of the sieve and progression searches. The quick evidence checker checks recorded arithmetic and reports. The full replay checks the searches themselves.
