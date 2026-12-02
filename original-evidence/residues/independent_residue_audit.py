"""Audit the two Gaussian cyclotomic norms, the residue/density formulas, and sample primes.
Requires SymPy for an independent direct polynomial check at the end.
"""
from array import array
from fractions import Fraction
from math import gcd, prod, isqrt, pi
from sympy import Poly, Symbol, cyclotomic_poly

LIMIT = 200001
BITS = 128
RING = 3 * (1<<BITS)

def require(check, context):
    if not check:
        raise ArithmeticError(context)

def capped_v2_zero(x):
    if x % (1<<BITS) == 0:
        return BITS
    return (x & -x).bit_length()-1

def actual_pair_all():
    # For odd m, w=(1+i)^m. Advancing m by two multiplies w by 2i.
    a=b=1
    u,v=[0]*(LIMIT+1),[0]*(LIMIT+1)
    for m in range(1,LIMIT+1,2):
        u[m]=((a-1)**2 + b*b)%RING
        v[m]=((a+1)**2 + b*b)%RING
        a,b= -2*b%RING,2*a%RING
    # Divide each nonprimitive norm out of every odd proper multiple.
    for m in range(1,LIMIT+1,2):
        iu,iv=pow(u[m],-1,RING),pow(v[m],-1,RING)
        for k in range(3*m,LIMIT+1,2*m):
            u[k]=u[k]*iu % RING
            v[k]=v[k]*iv % RING
    return u,v

def factor_sieve():
    ptr=array('I',range(LIMIT+1))
    for p in range(3,isqrt(LIMIT)+1,2):
        if ptr[p]==p:
            for m in range(p*p,LIMIT+1,2*p):
                if ptr[m]==m: ptr[m]=p
    return ptr

def factors(n,ptr):
    out=[]
    while n>1:
        p=ptr[n]
        out.append(p)
        while n%p==0: n//=p
    return out

def direct_gaussian(coeffs, sign):
    a,b=0,0
    for c in coeffs:
        a,b=sign*(a-b)+int(c),sign*(a+b)
    return a*a+b*b

def v2_exact(x):
    return (x&-x).bit_length()-1 if x else float('inf')

def predicted_v(m,ps):
    s=m//prod(ps)
    if s>1: return ((s+1)//2,)*2
    p=next((p for p in ps if p!=3),None)
    return (2,(p+1)//2 if p is not None else float('inf'))

def main():
    u,v=actual_pair_all()
    ptr=factor_sieve()
    ks=(3,4,5)
    counts={k:0 for k in ks}
    for m in range(1,LIMIT+1,2):
        ps=factors(m,ptr)
        expected=predicted_v(m,ps)
        seen=tuple(sorted(capped_v2_zero(x-1) for x in (u[m],v[m])))
        require(seen==tuple(min(x,BITS) for x in expected),(m,'v2',seen,expected))
        if m>1:
            c=2 if len(ps)==1 and ps[0]%8 in (5,7) else 1
            require(u[m]%3==v[m]%3==c,(m,'mod3'))
        for k in ks:
            if max(seen)<k: counts[k]+=1
    print(f'Gaussian recurrence modulo 3*2^{BITS}, followed by inversion on odd multiples: all {(LIMIT+1)//2} odd m through {LIMIT} passed.')
    x=Symbol('x')
    for m in range(1,512,2):
        coeffs=Poly(cyclotomic_poly(m,x),x).all_coeffs()
        h,j=(direct_gaussian(coeffs,s) for s in (1,-1))
        require(gcd(h,j)==1,(m,'coprimality'))
        require(h*j==cyclotomic_poly(4*m,x).subs(x,2),(m,'cyclotomic product'))
        require((h%RING,j%RING)==(u[m],v[m]),(m,'polynomial evaluation'))
        require(tuple(sorted((v2_exact(h-1),v2_exact(j-1))))==predicted_v(m,factors(m,ptr)),(m,'exact v2'))
    print('Also verified all exact norms and valuations by expanding Gaussian cyclotomic polynomials for 256 odd m through 511.')
    for k,c in zip(ks,(Fraction(1,6),Fraction(17,30),Fraction(227,280))):
        M=2*k-1
        ps=[n for n in range(5,M,2) if ptr[n]==n]
        c2=2*(1-prod(Fraction(p,p+1) for p in ps)+sum(Fraction(1,s*prod(p+1 for p in factors(s,ptr))) for s in range(3,M,2)))
        require(c2==c,('density',k,c,c2))
        print(f'k={k}: {counts[k]} half-residue witnesses among exponents up to {2*LIMIT}; exact proven limiting witness density coefficient {c}/pi^2 = {float(c)/pi**2*100:.6f} percent.')
    cases={14:(29,113),26:(53,1613),98:(197,4981857697937),666:(13441213,449818591141),1962:(17951056093,49346313013)}
    for n,pp in cases.items():
        for p in pp:
            require(all(p%d for d in range(2,isqrt(p)+1)),(n,p,'primality by trial division'))
            dord=next(d for d in range(1,2*n+1) if pow(2,d,p)==1)
            require(dord==2*n and p%(12 if n<=98 else 8)==5,(n,p,dord,'order or residue'))
    print('Eight- and twelve-modulo sample witnesses all confirmed by trial division and least-order enumeration.')
if __name__=='__main__':
    main()
