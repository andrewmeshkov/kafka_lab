from common import *
import subprocess,sys,csv
def elapsed(t):return (datetime.now(timezone.utc)-datetime.fromisoformat(t)).total_seconds()
log=Path('logs/experiment.txt').read_text('utf8').splitlines()
first=log[0].split()[0]
kill=next(x.split()[0] for x in log if ' KILL ' in x)
c=consumer(group)
assert offset(c)==(150,75)
phase='pause'
with open('results/lag.csv','a',encoding='utf8',newline='') as f:
    while True:
        end,off=offset(c)
        n=int(Path('sink_count').read_text() or 0)
        row=[now(),round(elapsed(first),3),phase,end,off,end-off,n,end-n]
        csv.writer(f).writerow(row); f.flush()
        print(*row,flush=True)
        if phase=='pause' and elapsed(kill)>=120:
            assert off==75
            print(now(),'RESTART after',round(elapsed(kill),3),flush=True)
            model=subprocess.Popen([sys.executable,'-u','decision.py'],stdout=open('logs/decision.txt','ab'),stderr=subprocess.STDOUT)
            phase='resume'
        if phase=='resume' and model.poll() not in (0,None):raise RuntimeError('decision')
        if off==n==150:break
        time.sleep(3 if phase=='resume' else min(10,max(.1,120-elapsed(kill))))
    assert model.wait(40)==0
    print(now(),'FINISH',flush=True)
c.close()
