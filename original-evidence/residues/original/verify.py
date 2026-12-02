"""Independent checks of the residue classification. Requires standard Python 3.9+."""
from math import gcd, isqrt, prod


def divisors(m):
    out = []
    for d in range(1, isqrt(m) + 1):
        if m % d == 0:
            out.append(d)
            if d*d != m:
                out.append(m//d)
    return sorted(out)


def prime_factors(m):
    factors = []
    p = 2
    while p*p <= m:
        if m%p == 0:
            factors.append(p)
            while m%p == 0:
                m //= p
        p += 1 if p==2 else 2
    if m>1:
        factors.append(m)
    return factors


def raw_norm(d, sign):
    # Powers of 1+i have argument pi*d/4, with cosine sign given by d mod 8.
    value = 2**((d+1)//2)
    return 2**d + 1 - sign*(value if d%8 in (1,7) else -value)


def v2(n):
    return (n & -n).bit_length()-1 if n else float('inf')


def check_order(n, p):
    if prime_factors(p)!=[p]:
        raise ArithmeticError(("composite",p))
    if pow(2,n,p)!=p-1 or any(pow(2,(2*n)//q,p)==1 for q in prime_factors(2*n)):
        raise ArithmeticError(("order",n,p))


def run(maximum=4999):
    halves = {}
    matched = 0
    for m in range(1, maximum+1, 2):
        smaller = divisors(m)[:-1]
        pair = []
        for side,sign in enumerate((1,-1)):
            den = prod(halves[d][side] for d in smaller)
            h, rem = divmod(raw_norm(m,sign),den)
            if rem:
                raise ArithmeticError(("split",m,side))
            pair.append(h)
        u,v = pair
        halves[m] = (u,v)
        if gcd(u,v)!=1:
            raise ArithmeticError(("gcd",m))
        primes = prime_factors(m)
        s = m//prod(primes)
        if s>1:
            predicted = [(s+1)//2]*2
        else:
            q = next((p for p in primes if p!=3), None)
            predicted = [2,(q+1)//2 if q is not None else float("inf")]
        if sorted((v2(u-1),v2(v-1)))!=predicted:
            raise ArithmeticError(("v2",m))
        if m>1:
            expect = 2 if len(primes)==1 and primes[0]%8 in (5,7) else 1
            if (u%3,v%3)!=(expect,expect):
                raise ArithmeticError(("mod 3",m))
        if u%16!=1 and v%16!=1:
            matched+=1
    print("All classifications verified for",len(halves),"odd m through",maximum)
    print("Both halves unequal to 1 modulo 16 at",matched,"of those indices")
    for n,pair in [(14,(29,113)),(26,(53,1613)),(98,(197,4981857697937))]:
        for p in pair:
            check_order(n,p)
            if p%12!=5:
                raise ArithmeticError(("mod 12",p))
        print("Exponent",n,"has fresh 5 modulo 12 witnesses",*pair)


if __name__=="__main__":
    run()
