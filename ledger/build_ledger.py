import sys, json
k=int(sys.argv[1]); certs=json.load(open("certificates.json"))
surv={int(l.split()[0]):list(map(int,l.split()[2:])) for l in open(f"surv{k}.txt")}
lines=[l.strip() for l in open(f"led{k}.raw")]
seen={int(l.split()[1]) for l in lines}
for L in sorted(surv):
    if L in seen: continue
    if str(L) in certs:
        ps=sorted(map(int,certs[str(L)]["period_primes"]))
        lines.append(f"FACTORED {L} 0 {len(ps)} "+" ".join(map(str,ps)))
    elif k==10 and L==369636:
        ps=[369637,739273,1108909,8131993,12197989,20699617,137134957,1149937597,12770184529]
        lines.append(f"SCAN {L} 175769141987274288 {len(ps)} "+" ".join(map(str,ps)))
    else: raise SystemExit(f"no disposition for {L}")
lines.sort(key=lambda l:int(l.split()[1]))
open(f"ledger_a{k}.txt","w").write("\n".join(lines)+"\n"); print(k,len(lines),"ledger lines")
