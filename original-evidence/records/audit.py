import json
from math import prod,gcd
from pathlib import Path
from functools import cache
from itertools import combinations
from sympy import factorint,divisors,mobius, integer_nthroot
from flint import fmpz
base=Path(__file__).resolve().parent
def load(p):return json.loads((base/p).read_text())
def radical_primes(x):
    return [p for p in factorint(x)]
def phi_part(n):
    if n==0:return 2
    o=2*n
    den=num=1
    for d in divisors(o):
       a=int(mobius(o//d))
       if a<0:den*=2**d-1
       if a>0:num*=2**d-1
    result,rem=divmod(num,den)
    assert rem==0
    while (x:=gcd(result,o))>1: result//=x
    return result
def primitive_direct(n):
    # Strip from A(n) all primes which divide any earlier A(e) for a divisor e | n with n/e odd.
    result=2**n+1
    old=prod(2**e+1 for e in divisors(n) if e<n and (n//e)%2)
    while (x:=gcd(old,result))>1:result//=x
    return result
D=load('initial/prime_counts.json')
rows={r['n']:r for r in D['rows']}
assert len(rows)==len(D['rows'])
assert set(rows)==set(range(1371))|set(range(2,2403,4))
assert (base/'initial/prime_counts.json').read_bytes()==(base/'final/sixteen/earlier/prime_counts.json').read_bytes()
for n,r in rows.items():
    ps=[int(s) for s in r['primes']];cs=[int(s) for s in r['composite_residuals']]
    prim=phi_part(n);exps=r['multiplicities']
    assert prod(p**e for p,e in zip(ps,exps))*prod(cs)==prim
    assert len(exps)==len(ps) and all(0<e for e in exps)
    assert all(gcd(a,b)==1 for a,b in combinations(ps+cs,2))
    assert r['exact_count']==(len(ps) if not cs else None)
    assert r['lower_bound']==len(ps)+2*len(cs)
    if n==0:continue
    assert all(pow(2,n,p)==p-1 and all(pow(2,2*n//q,p)!=1 for q in radical_primes(2*n)) for p in ps)
print('Rows:',len(rows),'exact:',sum(r['exact_count']!=None for r in rows.values()),flush=True)
G=list(range(2,2400,4))
assert all(rows[n]['exact_count']!=None for n in G)
for k in range(1,16):
    assert D['family_first_at_least'][str(k)]==next(n for n in G if rows[n]['exact_count']>=k)
    assert D['family_first_exact'][str(k)]==next(n for n in G if rows[n]['exact_count']==k)
def split(n,primes,composites=None):
    m=n//2; v=2**((m+1)//2); a=2**m+1-v; b=a+2*v
    ps=list(map(int,primes));cs=list(map(int,composites or ()))
    assert a*b==2**n+1 and gcd(a,b)==1
    assert all((a%c==0) != (b%c==0) for c in ps+cs)
    return tuple(sum(h%p==0 for p in ps)+2*sum(h%c==0 for c in cs) for h in (a,b))
for n in (1370,1834,2246):
    print(n,'new primes:',rows[n]['exact_count'],'half counts', split(n,rows[n]['primes']),flush=True)
assert max(rows[n]['exact_count'] for n in G)==15
assert D['first_13_possible_exponents']==[n for n in range(1371) if rows[n]['exact_count']==13 or (rows[n]['exact_count'] is None and rows[n]['lower_bound']<=13)]
print('First exactly 13 across all exponents:',len(D['first_13_possible_exponents']),'candidates',D['first_13_possible_exponents'][0],D['first_13_possible_exponents'][-1],flush=True)
f=load('final/sixteen/exclusions/exact82.json')
e={r['n'] for r in f}
c=load('final/sixteen/exclusions/candidate669.json')
assert len(e)==len(f)==82 and c==sorted(set(range(2402,5403,4))-e)
assert not any(r['composite_residuals'] for r in f)
for row in f:
    n=row['n']; part=primitive_direct(n); ps=list(map(int,row['primes']))
    assert len(set(ps))==len(ps)
    for p in ps:
        assert part%p==0
        while part%p==0:part//=p
    assert part==1
assert max(len(r['primes']) for r in f)==14
print('Exclusions:',len(e),'remaining:',len(c),'range',c[0],c[-1],flush=True)
for path in ('intermediate/sixteen-primes/novel_case_13098.json','final/sixteen/case_5402.json'):
    row=load(path); n=row['n']; ps=list(map(int,row['primes']));cs=list(map(int,row['composite_residuals']))
    assert prod(ps+cs)==phi_part(n)==primitive_direct(n)
    assert all(gcd(a,b)==1 for a,b in combinations(ps+cs,2))
    print(n,len(ps),'primes and composite residual digits',list(map(lambda i:len(str(i)),cs)),'lower bound by half',split(n,ps,cs),flush=True)
r=rows[1147];C=int(r['composite_residuals'][0])
B=2294*2**42+1
assert len(r['primes'])==1 and int(r['primes'][0])==305771849
assert C==3*(2**1147+1)//((2**31+1)*(2**37+1)*305771849) and len(str(C))==317
assert B**19<C<B**20 and not fmpz(C).is_perfect_power() and not fmpz(C).is_prime()
print('1147 candidate B:',B,'inherited primes stripped; 3 to 20 if sieve verified',flush=True)
bf=base/'b086257.txt'
if bf.exists():
    reference={int(j.split()[0]):int(j.split()[1]) for j in bf.read_text().splitlines() if j.strip() and not j.startswith('#')}
    assert set(reference)==set(range(1129))
    assert all(rows[n]['exact_count']==v for n,v in reference.items())
    print('1129 OEIS reference values agree',flush=True)
print('Cross-check passed.',flush=True)
