from sympy import isprime, n_order, factorint
import re
hs=[int(x) for f in ("upA.out","upB.out") for x in re.findall(r"hit (\d+)",open(f).read())]
for h in sorted(hs):
    p=isprime(h); print(h, "prime" if p else "composite", n_order(2,h) if p else factorint(h))
print("total hits",len(hs))
for f in ("upA.out","upB.out"):
    print([l for l in open(f) if l.startswith("DONE")])
