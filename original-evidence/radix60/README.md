# Fresh arithmetic check of the exceptional period

The original last-stage search tests whether 2^184818 is −1 modulo p, where p = 369636k+1. The root calculation proved that all possible p in the remaining interval must lie between 10^15 and 175769141987274288, inclusive at the upper end. The files here compute the same congruence with a second Montgomery representation. The main search archive uses a scale of 2^104 and two successive divisions by 2^52. The additive small-prime sieve and progression enumeration are shared. The polynomial identity and the exponentiation constants in this audit kernel differ.

## Why the arithmetic works

Let B=2^52 and R=2^60=256B. Write x=x₀+Bx₁ and p=p₀+Bp₁, with low limbs in [0,B). All moduli are positive odd and smaller than 2^58. Given 0 ≤ x < p, compute m=x² p⁻¹ modulo R in [0,R). The odd modulus has an inverse modulo R. Then the exact integer z=(x²−mp)/R is congruent to x²/R modulo p. Because x < p < R and 0 ≤ m < R, the exact quotient is greater than −p and less than p. When z<0, adding p produces its canonical residue.

To compute z exactly, use the fact that the remainders of x² and mp modulo R are equal. Calculate z as the difference of floor(x²/R) and floor(mp/R). For a=a₀+Ba₁, b=b₀+Bb₁ the quotient is

    floor(ab/R) = floor((floor(a₀b₀/B) + a₀b₁ + a₁b₀)/256) + 2^44 a₁b₁.

The low-limb high product in the inner floor uses a 52-bit integer instruction. For x², high limbs are at most 63. For mp, m₁ ≤ 255 and p₁ ≤ 63. The magnitude of either inner sum is below 319·2^52, which is below 2^61. Products by 2^44, subsequent signed differences, and the single correction fit in signed 64-bit lanes. The modular low multiplications intentionally wrap modulo 2^64 before masking the low 60 bits. The starting inverse approximation (3p XOR 2) is correct modulo 16 for every odd p by checking the eight odd residues modulo 16. Four Newton steps v ← v(2−pv) double the number of correct bits at each step and give the required inverse.

Let E=184818+60. At the leading binary prefix v=E>>12=45, the representation R·2^(−v) is the small integer 32768. For each of the remaining twelve bits, Montgomery squaring appends a zero to v. If the bit is one, modular halving appends the one instead. For odd p, dividing an even residue by two or adding p to an odd residue before dividing by two gives the exact inverse of two modulo p. At the end the ordinary residue is 2^(−184818) mod p. It equals −1 exactly when the forward power equals −1 for any odd modulus, prime or composite.

## Running the check

On 64-bit Linux with AVX-512 IFMA and OpenMP, use the saved ledger from the main search archive.

    python verify_ranges.py /path/to/ten/run-evidence/passed_ranges.tsv --threads 8

Before the full sweep, the audit challenged 1,048,576 complete residues of the production 32-lane kernel against direct modular exponentiation using unsigned 128-bit integer products. It also placed known hits in every output bit of the mask. To reproduce those challenges, run

    c++ -O3 -std=c++17 -march=native -fopenmp packed_test.cpp -o test_radix60
    ./test_radix60

Each block is checked against the reference range, remaining modulus count, number of congruence hits, and exact sorted hit list. The main archive supplies prime factorizations of all hits, the order test eliminating the sole prime hit, and the proof that the upper bound on k is exhaustive.

The same radix-2^60 program can check the entire initial interval independently. Its smallest modulus there is 369637, exceeding both the starting residue 32768 and the sieve bound. Run `python check_first_nine.py --threads 8` with python-flint installed to sieve every possible multiplier from 1 through 2705364196 and recover the nine primes of order 369636 below 10^15. The proof bounds above continue to hold throughout this prefix.


The ordinary search was regenerated from the reference bundle, including the entire prime-order table up to one billion. The stage logs are check.log, shortlist.log and ordinary.log. Their computed inputs and output are reproducible with the main bundle's ten/verify.py. The recorded environment is in environment.log. The reference bundle and the fresh, independently calculated ledger are identified by SHA-256 digests. The independent arithmetic shares the original code's small-prime divisibility sieve, which discards exactly multiples of sieve primes in the progression.
