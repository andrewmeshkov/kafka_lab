from common import *
import subprocess,sys,csv
def start(name,*args):
    return subprocess.Popen([sys.executable,'-u',name+'.py',*args],stdout=open('logs/'+name+'.txt','ab' if name=='decision' and not args else 'wb'),stderr=subprocess.STDOUT)
def log(*a):print(now(),*a,flush=True)
c=consumer(group)
assert offset(c)==(0,0) and not Path('checkpoint').exists()
sink=start('sink')
model=start('decision','--barrier')
source=start('producer')
phase='run'
t0=time.monotonic()
with open('results/lag.csv','w',encoding='utf8',newline='') as f:
    w=csv.writer(f)
    w.writerow(['time','elapsed','phase','end','committed','group_lag','iceberg','backlog'])
    def sample():
        end,off=offset(c)
        n=int(Path('sink_count').read_text() or 0) if Path('sink_count').exists() else 0
        row=[now(),round(time.monotonic()-t0,3),phase,end,off,end-off,n,end-n]
        w.writerow(row);f.flush()
        print(*row,flush=True)
        return off,n
    while True:
        off,n=sample()
        for p in ([source,sink] if phase=="pause" else [source,sink,model]):
            if p.poll() not in (0,None):raise RuntimeError(p.args)
        if phase=='run' and Path('checkpoint').exists():
            model.kill();model.wait()
            log('KILL',model.pid,model.returncode)
            phase='pause'
            mark=time.monotonic()
            sample()
        if phase=='pause' and time.monotonic()-mark>=120:
            assert off==75
            log('RESTART after',round(time.monotonic()-mark,3))
            model=start('decision')
            phase='resume'
        if off==n==150:break
        time.sleep(3 if phase!='pause' else min(10,max(.1,120-time.monotonic()+mark)))
    for p in ([source,sink] if phase=="pause" else [source,sink,model]):assert p.wait(timeout=45)==0
    log('FINISH')
c.close()


