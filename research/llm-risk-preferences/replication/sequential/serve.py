"""One sheet per invocation, with an opaque receipt to prevent advance submissions."""
from pathlib import Path
import sys, re, json, secrets, time, fcntl
root=Path(__file__).resolve().parent
forms=root.parent/'experiment/forms'
key,*args=sys.argv[1:]
assert re.fullmatch('[abcdxp][1-6]',key)
log=root/'logs'/f'{key}.jsonl'
answers=root/'raw'/f'{key}.txt'
start=(forms/'start.txt').read_text().splitlines()
sheets=['\n'.join(start[:4])]+start[-2:]+(forms/f'{key[1]}.txt').read_text().splitlines()
labels=['check','T1','T2']+[f'{i:02}' for i in range(1,51)]
assert len(sheets)==len(labels)
with log.open('a+') as f:
    fcntl.flock(f,fcntl.LOCK_EX)
    f.seek(0)
    events=list(map(json.loads,f))
    lines=answers.read_text().splitlines() if answers.exists() else []
    n=len(lines)
    if n==53: sys.exit('Complete')
    if args:
        if not events or args[0]!=events[-1]['token']:
            sys.exit('Use the current code. Run again without an answer to see this sheet.')
        answer=' '.join(args[1:])
        if n==0 and answer!='9 20':
            sys.exit('Check your two numerical answers. Retry with the same code.')
        if n and not re.fullmatch('[AB]{20}',answer):
            sys.exit(f'Format error. Received {len(answer)} characters. Retry the same code with 20 A/B letters.')
        with answers.open('a') as out:
            print((labels[n]+' ' if n else '')+answer,file=out)
        n+=1
    token='q'+secrets.token_hex(2)
    print(json.dumps(dict(next=n,token=token,ts=time.time_ns(),accepted=bool(args))),file=f)
    if n==53: print('Complete')
    else:
        print(sheets[n])
        print('Submit: python q.py',key,token,'<two numbers>' if n==0 else '<20 letters>')
