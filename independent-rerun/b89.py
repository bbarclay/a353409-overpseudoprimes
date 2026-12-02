import numpy as np, math, sys
from sympy import totient, divisors, mobius, primefactors
E=10**9
key=np.fromfile("pairs.bin",dtype=np.uint64)
L=(key>>np.uint64(32)).astype(np.int64); p=(key&np.uint64(0xffffffff)).astype(np.int64)
st=np.flatnonzero(np.r_[True,L[1:]!=L[:-1]]); cnt=np.diff(np.r_[st,len(L)])
lp=np.log(p.astype(np.float64)); cs=np.r_[0,np.cumsum(lp)]
def phi2(Lv):
    num=1;den=1
    for d in divisors(Lv):
        mu=mobius(Lv//d)
        if mu==1: num*=(2**d-1)
        elif mu==-1: den*=(2**d-1)
    return num//den
for k,Nk in [(8,98117433931341406381352476618801951316878459720486433149),(9,1252977736815195675988249271013258909221812482895905512953752551821)]:
    B=int(round(Nk**(1/k)))
    while B**k>Nk: B-=1
    while (B+1)**k<=Nk: B+=1
    lnN=math.log(Nk)
    rel=np.flatnonzero(p[st]<=B)
    Lr=L[st[rel]]; Mr=np.where(Lr%2==0,Lr,2*Lr).astype(np.float64); m=cnt[rel]
    t=np.minimum(m,k); lb=cs[st[rel]+t]-cs[st[rel]]
    k0=np.ceil(E/Mr)
    for j in range(k):
        need=(m<k)&(j<(k-m)); lb=lb+np.where(need,np.log(Mr*(k0+j)+1),0.0)
    surv=rel[lb<=lnN+1e-9]
    print(f"k={k} cutoff B={B} relevant periods={len(rel)} survivors={len(surv)}")
    with open(f"rin{k}.txt","w") as f:
        for i in surv:
            Lv=int(L[st[i]]); mv=int(cnt[i]); ps=[int(x) for x in p[st[i]:st[i]+min(mv,k)]]
            lnC=-1.0
            if totient(Lv)<=6000:
                C=phi2(Lv)
                for q in p[st[i]:st[i]+mv]: C//=int(q)
                q=max(primefactors(Lv))
                while C%q==0: C//=q
                lnC=0.0 if C==1 else math.log(C)
            pf=primefactors(Lv)
            f.write(f"{Lv} {min(mv,k)} {lnC:.15f} {len(pf)} {' '.join(map(str,pf))} {' '.join(map(str,ps))}\n")
