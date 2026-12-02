"""Prove that 2**5402+1 introduces at least 16 distinct primes.

Run python verify_5402.py with case_5402.json in the same directory.
Only Python's standard library is needed.
"""
import json
from functools import lru_cache
from math import gcd, isqrt, prod
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def floor_root(value, degree):
    if degree == 2:
        return isqrt(value)
    lower = 1
    upper = 1 << ((value.bit_length() + degree - 1) // degree)
    while lower + 1 < upper:
        mid = (lower+upper)//2
        if mid**degree <= value:
            lower = mid
        else:
            upper = mid
    return upper if upper**degree <= value else lower


def check_case():
    data = json.loads(Path(__file__).with_name('case_5402.json').read_text())
    certs = data['pratt_certificates']

    @lru_cache(None)
    def certify_prime(p):
        if p == 2:
            return
        require(p>2 and p%2==1, 'Invalid prime')
        cert = certs[str(p)]
        factors = {int(q): e for q,e in cert['p_minus_one'].items()}
        require(all(2<=q<p and isinstance(e,int) and e>=1 for q,e in factors.items()),
                'Invalid smaller factor')
        require(prod(q**e for q,e in factors.items())==p-1,'Incomplete p-1')
        for q in factors:
            certify_prime(q)
        a = cert['witness']
        require(pow(a,p-1,p)==1,'Invalid Fermat witness')
        require(all(gcd(pow(a,(p-1)//q,p)-1,p)==1 for q in factors),
                'Invalid Lucas primality certificate')
        # For any prime r|p these checks imply ord_r(a)=p-1, hence r>=p.

    n = 5402
    require(data['n']==n,'Wrong exponent')
    raw = 2**n+1
    old = (2**74+1)*(2**146+1)
    primitive, remainder = divmod(5*raw,old)
    require(remainder==0 and raw%primitive==0 and gcd(primitive,old)==1,
            'Primitive-part arithmetic failed')
    # The order of 2 at any odd prime dividing raw is 4d with d|37*73.
    # A smaller order divides 4*37 or 4*73 and implies that the prime divides old.
    primes = list(map(int,data['primes']))
    residuals = list(map(int,data['composite_residuals']))
    listed = primes + residuals
    require(all(v>1 for v in listed) and prod(listed)==primitive,
            'Incomplete decomposition')
    require(all(gcd(x,y)==1 for j,x in enumerate(listed) for y in listed[j+1:]),
            'Overlapping listed factors')
    for p in primes:
        certify_prime(p)
    for c in residuals:
        require(gcd(c,3)==1 and pow(3,c-1,c)!=1,'Composite witness failed')
        for k in range(2,c.bit_length()):
            if any(k%j==0 for j in range(2,isqrt(k)+1)):
                continue
            require(floor_root(c,k)**k!=c,'Remainder is a perfect power')
    lower = len(primes)+2*len(residuals)
    require(lower>=16,'Insufficient lower bound')
    print(f'Exponent {n} introduces at least {lower} distinct primes.')
    print(f'{len(primes)} certified primes and {len(residuals)} disjoint composites, '
          'each having at least two distinct prime factors.')


if __name__ == '__main__':
    check_case()
