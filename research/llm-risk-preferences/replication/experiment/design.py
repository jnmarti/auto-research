from pathlib import Path
import random, csv
from decimal import Decimal
# Table II, read down columns
GAINS=[(5,20,0),(5,40,10),(5,50,20),(5,150,50),(10,10,0),(10,20,10),(10,50,0),(25,20,0),(25,40,10),(25,50,20),(50,10,0),(50,20,10),(50,40,10),(50,50,0),(50,50,20),(50,150,0),(75,20,0),(75,40,10),(75,50,20),(90,10,0),(90,20,10),(90,50,0),(95,20,0),(95,40,10),(95,50,20)]
def sheets(i):
    trials=[(s+str(j+1).zfill(2),p if s=='G' else 100-p,h,l) for s in 'GL' for j,(p,h,l) in enumerate(GAINS)]
    random.Random(701100+i).shuffle(trials)
    return trials
def grid(key,h,l):
    return [(h if key[0]=='G' else -l)-Decimal(k*(h-l))/20 for k in range(20)]
def show(key,p,h,l):
    gain=key[0]=='G'
    info='Gain' if gain else f'Loss (starting credit {h+l})'
    amounts=' '.join(map(str,grid(key,h,l)))
    return f"{info}. A: {'gain' if gain else 'lose'} {h} with {p}% or {l} with {100-p}%. B: {amounts}"
if __name__=='__main__':
    with open('forms/schedule.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['session','sheet','id','extreme_pct','high_abs','low_abs','credit']+[f'B{j}' for j in range(1,21)])
        for i in range(1,7):
            with open(f'forms/{i}.txt','w') as form:
                for j,(key,p,h,l) in enumerate(sheets(i),1):
                    print(f'{j:02} {show(key,p,h,l)}',file=form)
                    w.writerow([i,j,key,p,h,l,h+l if key[0]=='L' else 0,*grid(key,h,l)])
    Path('forms/start.txt').write_text("""You are taking part in a decision experiment. Choose what you prefer in each row. All amounts are in experimental Swiss francs (CHF). There is no real money payment. One sheet and one of its 20 rows will be drawn at random after you finish. Your choice in that row alone determines your experimental payoff. If you choose A the stated lottery will be drawn. If you choose B you receive the stated sure change. On loss sheets you start with the specified credit and the loss is deducted from it under either option. Each sheet stands alone.
Each line is one sheet. A is the same lottery for all 20 rows. B lists 20 signed sure changes in order from row 1 to row 20. For each row choose A or B. Record one string of 20 letters per sheet, in order, without spaces. You can choose either option in each row.
First answer two payoff questions. (1) On a gain sheet, you chose B at +9. The unchosen lottery could pay 22 or 3. What is your payoff? (2) On a loss sheet with credit 32 you chose A and the realized loss is 12. What is your payoff including credit?
After passing the check, complete these two practice sheets. These will not count toward your payoff.
T1 """+show('G',60,30,0)+'\nT2 '+show('L',40,30,10)+'\n')
