"""Cross-check every archived block on a deterministic 100,000-multiplier window.

Input files: ten/exceptional_avx512.cpp and ten/run-evidence/{result.json,passed_ranges.tsv}
from ten_prime_proof_and_sequence_results.zip. Standalone audit source sits beside this file.
Requires Python 3.9+ and a C++17 compiler for AVX-512 IFMA and OpenMP.
"""
import csv
import json
import os
import subprocess
import tempfile
from pathlib import Path
from hashlib import sha256

def require(condition, msg):
    if not condition: raise ValueError(msg)

directory=Path(__file__).resolve().parent
data=directory/'ten'/'run-evidence'
d=369636
def run():
    with (data/'passed_ranges.tsv').open() as file:
        rows=list(csv.DictReader(file,delimiter='\t'))
    groups=[]
    for i,row in enumerate(rows):
        lo,hi=int(row['first_k']),int(row['last_k'])
        width=100000
        salt=f'A353409(10) exceptional sample audit version 1: {lo}..{hi}'
        gap=int.from_bytes(sha256(salt.encode()).digest(),'big')%(hi-lo+2-width)
        groups.append((f'sample-{i+1}',lo+gap,lo+gap+width-1))
    raw=[n for n,_ in json.loads((data/'result.json').read_text())['hits_and_prime_factorizations']]
    for i,p in enumerate(raw):
        k=(p-1)//d
        groups.append((f'hit-{i+1}',k-128,k+128))
    seeds=(369637,739273,1108909,8131993,12197989,20699617,137134957,1149937597,12770184529)
    for i,p in enumerate(seeds):
        k=(p-1)//d
        groups.append((f'seed-{i+1}',k,k))
    text=''.join(f'{name} {lo} {hi}\n' for name,lo,hi in groups)
    with tempfile.TemporaryDirectory() as tmp:
        exe,original=Path(tmp)/'independent',Path(tmp)/'archived'
        flags=[os.environ.get('CXX','c++'),'-O3','-std=c++17','-march=native','-fopenmp']
        subprocess.run(flags+[str(directory/'independent_sample.cpp'),'-o',str(exe)],check=True)
        subprocess.run(flags+[str(directory/'ten'/'exceptional_avx512.cpp'),'-o',str(original)],check=True)
        independent=subprocess.run([str(exe)],input=text,text=True,capture_output=True,check=True)
        (directory/'sample-windows.txt').write_text(independent.stdout)
        results=independent.stdout.splitlines()
        require(len(results)==len(groups),'count')
        totals={}
        for (name,lo,hi),row in zip(groups, results):
            label,left,right,surv,marks,neg,*hits=row.split()
            require(label==name and (int(left),int(right))==(lo,hi),'window identifiers')
            hits=list(map(int,hits))
            require(int(marks)==len(hits),'independent hits')
            typ=name.split('-')[0]
            count=totals.setdefault(typ,[0,0,0,0,0])
            for j,num in enumerate([1,hi-lo+1,int(surv),int(neg),int(marks)]):count[j]+=num
            if typ=='seed':
                require(hits==[seeds[int(name.split('-')[1])-1]],'positive control')
                continue
            ref=subprocess.run([str(original),str(lo),str(hi),'32768','1'],text=True,capture_output=True,check=True).stdout.splitlines()
            summaries=[s.split() for s in ref if s.startswith('range ')]
            require(len(summaries)==1 and summaries[0][1]==f'{lo}..{hi}' and int(summaries[0][3])==int(surv),'archived presieve')
            ref_hits=sorted(int(s.split()[1]) for s in ref if s.startswith('hit '))
            require(ref_hits==hits and len(ref_hits)==int(summaries[0][5]),'archived raw residue list')
            expected=[p for p in raw if lo<=(p-1)//d<=hi]
            require(sorted(expected)==hits,'archived full-interval ledger')
        print('category / windows / all modular residues compared / survived sieving / unfiltered negative hits / same raw hits after sieving')
        for group,values in totals.items(): print(group,*values)
        print('Both scanners and the original full-interval ledger agree on all sample subintervals and all 18 hit windows.')
        print('Independent scalar exponentiation agreed on every modular residue, including input candidates eliminated by the small-prime sieve.')
        print('Each of nine prime positive controls was detected independently; sample does not establish exhaustive interval coverage.')
if __name__=='__main__':run()
