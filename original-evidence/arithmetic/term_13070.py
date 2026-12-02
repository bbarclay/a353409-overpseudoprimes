"""Check the eleven historical factors, the minimum witness, and >=15 new primes at exponent 13070.

Reads the included Mers Project excerpt for period 26140, and validates every
integer it uses independently. Requires Python 3.10+ and python-flint.
"""
from math import gcd, prod
from pathlib import Path
from flint import fmpz

def require(condition, message):
    if not condition:
        raise ArithmeticError(message)

def main():
    expected = 220234821729163723760451202150015761392848131842422766258893226606689972831789742141
    order = 26140
    factors = sorted(int(s.split(':')[1]) for s in Path(__file__).with_name('mers-record.txt').read_text().splitlines())
    require(len(set(factors)) == len(factors) == 11, 'Unexpected source record')
    require(prod(factors[:10]) == expected, 'Unexpected product')
    for p in factors:
        require(fmpz(p).is_prime() and pow(2, order//2, p) == p-1
                and all(pow(2, order//q, p) != 1 for q in (2,5,1307)),
                'Prime or exact order failed')
    # Remove every factor of 2^d-1 also present in a maximal proper subperiod.
    # The remainder consists exactly of prime powers whose prime has order d.
    primitive = 2**order-1
    for q in (2,5,1307):
        previous = 2**(order//q)-1
        while (c := gcd(primitive, previous)) > 1:
            primitive //= c
    m = order//4
    halves = [gcd(primitive,2**m+1+delta*2**((m+1)//2)) for delta in (-1,1)]
    require(gcd(*halves) == 1 and prod(halves) == primitive, 'Split incomplete')
    rows = []
    for half in halves:
        ps = [p for p in factors if half % p == 0]
        rest = half
        for p in ps:
            while rest % p == 0:
                rest //= p
        require(rest > 1 and gcd(3,rest)==1 and pow(3,rest-1,rest)!=1, 'Composite witness failed')
        require(not fmpz(rest).is_perfect_power(), 'Residual could be a prime power')
        rows.append((len(ps),len(str(rest))))
    print('Ten smallest historical factors multiply to the 84-digit witness.')
    print('All eleven identified primes have exact period 26140.')
    print('Identified prime counts and residual digit lengths by coprime half:',rows)
    print('Each residual has at least two distinct prime divisors. At least 15 first appearances at n=13070.')
if __name__=='__main__':main()
