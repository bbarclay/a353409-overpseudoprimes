import subprocess, sys
from math import prod
sys.set_int_max_str_digits(0)
src=open('fdb.py').read()
ns={}; exec(src.split("for L,(n,fs) in cases.items():")[0],ns); cases=dict(ns['cases'])
# period 2388: 2^1194+1
n=2**1194+1
fs=[5,13,797,2389,11941,121789,1162957,2008309,120424453,244109159209,76554648784441,2099073106303095025303885460879717918033130293]
f1=(2**199+1-4**50)//797
g=2**398+2**299+2**199+2**100+1; f2=g//10658031499267430517464327825060866333
f3=n//(prod(fs)*f1*f2)
cases[2388]=(n,fs+[f1,f2,f3])
from sympy import primefactors
out=[]
for L,(n,fs) in sorted(cases.items()):
    fs=list(fs); q=n//prod(fs)
    if q>1: fs.append(q)
    assert prod(fs)==n and len(set(fs))==len(fs), L
    r=subprocess.run(["gp","-q","--default","parisizemax=2G"],input="v=["+",".join(map(str,fs))+"];print(vector(#v,i,isprime(v[i])))\n",capture_output=True,text=True).stdout.strip()
    proven=r.replace(" ","")=="["+",".join(["1"]*len(fs))+"]"
    ex=sorted(f for f in fs if pow(2,L,f)==1 and all(pow(2,L//p,f)!=1 for p in primefactors(L)))
    line=f"period {L}: {len(fs)} factors, exact product OK, all proven prime by PARI isprime: {proven}; largest {len(str(max(fs)))} digits; primes of exact period {L}: {len(ex)}"
    print(line,flush=True); out.append((L,fs,ex,proven))
import json; json.dump({str(L):{"factors":[str(f) for f in fs],"period_primes":[str(f) for f in ex],"all_proven_prime":p} for L,fs,ex,p in out},open("certificates.json","w"),indent=1)
