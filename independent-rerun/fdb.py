from sympy import isprime, n_order
from math import prod
cases={
 397:(2**397-1,[2383,6353,50023,53993,202471,5877983,814132872808522587940886856743,1234904213576000272542841146073,6597485910270326519900042655193]),
 1572:(2**786+1,[5,13,12577,14149,33013,39301,342697,1994869,269665073,642811237,1865269177,2745098189,810791440841,2203107506077035781,12450751815271172041,308544695409769427309,726143484017702822117388229,148872056543513628821642952172163869,60248391245337620758268807423625926689]),
 1228:(2**614+1,[5,1229,7369,93329,254197,1021697,201846361,302756422009117,17803984478124349,104098941490565575247641178172348560863433]),
 828:(2**414+1,[5,13,37,109,277,829,1013,1657,3313,18217,30269,318781,853669,6542857,26785337149,5415624023749,70334392823809,25395382141805460457,496817081109150685921]),
 1076:(2**538+1,[5,2153,3229,5381,8609,4273873,1633401082697,3918695179304214327885157,185382112947811828276076281,122575221550682354302309961053,898904260625884249027566123577814531679366231253]),
}
for L,(n,fs) in cases.items():
    P=prod(fs)
    if n%P: print(L,"PRODUCT MISMATCH");continue
    q=n//P
    if q>1: fs=fs+[q]
    sqf=prod(fs)==n and len(set(fs))==len(fs)
    allp=all(isprime(f) for f in fs)
    # exact order L test without full n_order for big p: 2^L==1 and 2^(L/r)!=1
    from sympy import primefactors
    def exact(p): return pow(2,L,p)==1 and all(pow(2,L//r,p)!=1 for r in primefactors(L))
    k=[f for f in fs if exact(f)]
    print(L,"product ok",sqf,"all prime",allp,"#factors",len(fs),"cofactor digits" ,len(str(q)) if q>1 else 0,"| primes of exact period",len(k))
N=220234821729163723760451202150015761392848131842422766258893226606689972831789742141
print("---- exact minima for fully factored periods")
from sympy import primefactors
for L,(n,fs) in cases.items():
    P=prod(fs); q=n//P; fs=fs+([q] if q>1 else [])
    k=sorted(f for f in fs if pow(2,L,f)==1 and all(pow(2,L//r,f)!=1 for r in primefactors(L)))
    if len(k)>=10:
        v=prod(k[:10]); print(L,"min",len(str(v)),"digits", "vs N:", ">" if v>N else "<=", f"ratio {v/N:.3e}", "== (2^538+1)/5" if v==(2**538+1)//5 else "")
    else: print(L,"only",len(k),"primes -> impossible")
