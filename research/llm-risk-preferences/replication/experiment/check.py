import re,sys
from pathlib import Path
i=sys.argv[1]
assert i in '123456' and len(i)==1
a=Path(f'answers/{i}.txt').read_text().splitlines()
if a[0].split()!=['9','20']: sys.exit('Please review the payoff questions.')
for j,t in enumerate(['T1','T2']+[f'{k:02}' for k in range(1,51)] if len(a)>3 else ['T1','T2'],1):
    if j>=len(a) or not re.fullmatch(t+' [AB]{20}',a[j]): sys.exit('Check format of '+t)
if len(a)==3: print(Path(f'forms/{i}.txt').read_text())
else: assert len(a)==53; print('Complete')
