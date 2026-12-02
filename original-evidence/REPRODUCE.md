# Reproducing the audit

Read the included AUDIT.md for the statements, provenance, and the limits of each result. The commands below assume the extracted archive is the current working directory, Python 3.10 or newer and a 64-bit Linux system. Install python-flint and SymPy. The full prime searches additionally need a C++17 compiler and GMP headers. The accelerated arithmetic comparisons use AVX-512 IFMA and OpenMP on a compatible processor. Keep Python assertions enabled for the independent record checks.

## Short checks

```bash
python arithmetic/verify_claims.py
python arithmetic/term_13070.py
python reference/ten/check_ledger.py
python records/final/sixteen/verify_5402.py
python records/intermediate/sixteen-primes/verify_13098.py
python residues/independent_residue_audit.py
```

The first program checks the simple numerical claims and witnesses. The second checks all eleven factors from the historical Mers file, proves exact periods, and tests the two additional composite cofactors at 13,070. The ledger checker checks the listed interval endpoints, arithmetic and every recorded hit. A full rerun also tests every modulus absent from the hit list.

## Recompute the searches

```bash
python reference/eight-nine/verify.py --factors 8 --sieve-limit 45000000
python reference/eight-nine/verify.py --factors 9 --sieve-limit 85000000
python reference/ten/verify.py --avx512 --threads 8
python radix60/check_first_nine.py --threads 8
python radix60/verify_ranges.py reference/ten/run-evidence/passed_ranges.tsv --threads 8
python scalar-samples/check_sample.py
```

The ten-prime driver also supports a slower scalar-only run with the flags omitted. The second full exceptional-order implementation and its derivation are in radix60. Its driver reports each recomputed block after comparing the endpoints, survivor count and hit set. The scalar-samples program compares actual residues with ordinary forward powering. The independent order-group implementation and the early minima checker can share one user-retained prime-order stream, generated and verified by

```bash
c++ -O3 -std=c++17 reference/ten/prime_orders.cpp -o prime_orders
c++ -O3 -std=c++17 reference/ten/check_orders.cpp -o check_orders
./prime_orders 1000000000 orders.bin
./check_orders 1000000000 orders.bin
python reference/ten/independent/verify.py orders.bin
python arithmetic/verify_early.py orders.bin
```

The file orders.bin occupies about 407 MB and is regenerated locally. Allow sufficient memory for the one-billion prime sieve and its separate checker. The exceptional upper scan covers about 473 billion multipliers.

## Recompute the records

```bash
python records/initial/verify_counts.py
python records/audit.py
python records/final/sixteen/exclusions/verify_rows.py records/final/sixteen/exclusions/exact82.json
python records/initial/search_1147.py 19 --batches 16 --threads 3
python residues/original/verify.py
python residues/modulo-eight/residue_check.py
```

The archived record verifier checks every listed prime or unresolved cofactor, including primality, exact order and all required perfect-power exclusions. The second record audit reconstructs the primitive parts independently from cyclotomic products, compares all 1,129 published OEIS values, and validates the lists of finite candidates. The exponent-1147 search uses several GB of RAM. See the included logs and notes for run results.

## Data and attribution

The sequence problem and public bounds are Daniel Suteu's. The attached November 2026 OEIS search program credits Suteu with assistance from Claude AI and Google Gemini. This audit compares it against his separate 2022 conjectural filter. The official OEIS data and public factor archives are credited in AUDIT.md. The OEIS reference table for A086257 is credited to Max Alekseyev and contributors. OEIS data are provided by the OEIS Foundation and its contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The factor data in arithmetic/mers-record.txt are numeric facts extracted from the Mers Project's lowM.txt. The source directory records hashes, commit identifiers, scope and dates.
