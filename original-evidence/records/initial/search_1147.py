"""Prove a trial-factor cutoff for the primitive cofactor at exponent 1147.

Run with python-flint installed. Example: python search_1147.py 19 --batches 16 --threads 3
For inputs b and --batches h, check all 2294*k+1 for 1 <= k <= h*2**(2*b).
A gcd of 1 proves that none shares a prime divisor with the cofactor.
The interpolation approach follows Bostan, Gaudry and Schost (2007):
https://doi.org/10.1137/S0097539704443793
"""
import argparse
from math import gcd, prod
from time import monotonic

from flint import ctx, fmpz_mod_ctx, fmpz_mod_poly_ctx


def shifted_values(weight_poly, degree, start_num, start_den, count, ring, polys, modulus):
    """Evaluate an equally spaced degree-d interpolation at start+i by convolution.

    The weight at j is f(j)*(-1)**(d-j)/(j!*(d-j)!).
    Lagrange's formula multiplies sum_j weight[j]/(x-j) by prod_j (x-j).
    Treat x=(start_num/start_den)+i; work with integer denominators and
    cancel the net scale factor start_den**degree. A single inverse of the
    prefix product supplies all denominator inverses.
    """
    first = start_num - start_den * degree
    denominators = range(first, first + start_den * (degree + count), start_den)
    prefixes = [ring.one()]
    for value in denominators:
        prefixes.append(prefixes[-1] * value)
    common = gcd(int(prefixes[-1]), modulus)
    if common != 1:
        raise ArithmeticError(f"Noninvertible interpolation denominator; gcd = {common}")
    inverse_product = prefixes[-1].inverse()
    window = prefixes[degree + 1] * pow(start_den, -degree, modulus)
    for i in range(len(denominators) - 1, -1, -1):
        prefixes[i+1] = inverse_product * prefixes[i]
        inverse_product *= denominators[i]
    del prefixes[0]
    inverses = prefixes
    conv = weight_poly * polys(inverses)
    out = []
    for i in range(count):
        out.append(window * conv[degree+i])
        if i+1 < count:
            window = window * denominators[i+degree+1] * inverses[i]
    return out


def interpolation_weights(values, inverse_factorials, polys):
    degree = len(values)-1
    coeffs = [value * inverse_factorials[j] * inverse_factorials[degree-j]
              for j,value in enumerate(values)]
    for j in range((degree-1)%2, degree+1, 2):
        coeffs[j] = -coeffs[j]
    return polys(coeffs)


def block_product(modulus, stride, side, batches=1, verbose=False):
    """Return product(1+stride*k for k=1..batches*side**2) modulo modulus.

    H_d(t) = product(1+stride*(side*t+j), 1<=j<=d).
    H_(2d)(t) = H_d(t) * H_d(t+d/side).
    Sample, double, interpolate. At d=side, the first side values cover all k.
    """
    if side < 1 or side & (side-1):
        raise ValueError("Block size must be a power of two")
    ring = fmpz_mod_ctx(modulus)
    polys = fmpz_mod_poly_ctx(modulus)
    inv_fact = [ring.one()] * (side + 1)
    fact = ring.one()
    for i in range(2, side+1):
        fact *= i
    common = gcd(int(fact), modulus)
    if common != 1:
        raise ArithmeticError(f"Noninvertible factorial; gcd = {common}")
    inv_fact[-1] = fact.inverse()
    for i in range(side,0,-1):
        inv_fact[i-1] = inv_fact[i] * i
    degree = 1
    values = [ring(stride+1), ring(stride*(side+1)+1)]
    while degree < side:
        weight_poly = interpolation_weights(values, inv_fact, polys)
        # Split the target interval in two to keep peak memory bounded.
        denominator = side // degree
        first = shifted_values(weight_poly, degree, 1, denominator, degree+1, ring, polys, modulus)
        new_values = [v*w for v,w in zip(values, first)]
        del first, values
        left = shifted_values(weight_poly, degree, degree+1, 1, degree, ring, polys, modulus)
        right = shifted_values(weight_poly, degree, (degree+1)*denominator+1, denominator, degree, ring, polys, modulus)
        new_values.extend(v*w for v,w in zip(left,right))
        del left, right, weight_poly
        values = new_values
        degree *= 2
        if verbose and degree >= 16384:
            print(f"Constructed polynomial samples at degree {degree}",flush=True)

    weight_poly = interpolation_weights(values, inv_fact, polys) if batches>1 else None
    del inv_fact
    result = ring.one()
    for batch in range(batches):
        if batch == 1:
            # Start at side+1: H(side) was already computed and has the same
            # interpolation node as the polynomial used in this shift.
            next_values = shifted_values(weight_poly, side, side+1, 1, side-1, ring, polys, modulus)
            values = [values[-1]] + next_values
            del next_values
        elif batch > 1:
            values = shifted_values(weight_poly, side, side*batch, 1, side, ring, polys, modulus)
        for value in values[:side]:
            result *= value
        for i in sorted({0, side//2, side-1}):
            check = ring.one()
            pos = (batch*side+i)*side
            for j in range(1,side+1):
                check *= 1 + stride*(pos+j)
            if check != values[i]:
                raise ArithmeticError(f"Block {pos} disagrees with direct multiplication")
        if verbose and batches > 1:
            print(f"Batch {batch+1}/{batches}, cumulative gcd {gcd(int(result),modulus)}", flush=True)
    return int(result)


def get_cofactor():
    n = 1147
    # n=31*37. Every inherited prime divides 2**31+1 or 2**37+1.
    old = (2**31+1)*(2**37+1)//3
    cofactor, remainder = divmod(2**n+1, old*305771849)
    if remainder or gcd(cofactor,old*305771849) != 1:
        raise ArithmeticError("The supplied decomposition is inconsistent")
    return cofactor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bits", type=int)
    parser.add_argument("--batches", type=int, default=1)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    if args.bits < 1 or min(args.threads, args.batches) < 1:
        parser.error("bits, threads and batches must be positive")
    ctx.threads = args.threads
    start = monotonic()
    for side in (2,4,8,16):
        modulus, stride = 1000000007 * 1000000009, 2294
        calculated = block_product(modulus,stride,side,batches=3)
        direct = prod(stride*k+1 for k in range(1,3*side**2+1)) % modulus
        if direct != calculated:
            raise ArithmeticError("Small exact product test failed")
    c = get_cofactor()
    side = 2**args.bits
    z = block_product(c,2294,side,batches=args.batches,verbose=True)
    g = gcd(c,z)
    bound = 2294*args.batches*side**2+1
    print(f"Product modulo residual = {z}")
    print(f"GCD = {g}; end of verified progression = {bound}")
    if g == 1:
        count_bound = 1
        power = bound
        while power <= c:
            count_bound += 1
            power *= bound
        print(f"Upper bound including known primitive prime = {count_bound}")
    print(f"Elapsed seconds = {monotonic()-start:.1f}")


if __name__ == "__main__":
    main()
