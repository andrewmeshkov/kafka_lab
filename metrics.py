from pathlib import Path
import collections,csv,json,datetime as dt
def lines(n):return Path('logs',n+'.txt').read_text('utf-8-sig').splitlines()
def table(n):return list(csv.DictReader(open('results/'+n+'.csv',encoding='utf-8-sig')))
def at(x):return dt.datetime.fromisoformat(x)
dec=lines('decision')
reads=[l.split() for l in dec if l.startswith('READ ')]
commits=[l.split() for l in dec if l.startswith('COMMIT ')]
assert [int(r[2]) for r in reads]==list(range(150))
assert [int(r[2]) for r in commits]==list(range(1,151))
answers=table('answers')
src=table('input')
assert [r['vacancy_id'] for r in answers]==[r['vacancy_id'] for r in src]==[r[3] for r in reads]
assert len(set(r['vacancy_id'] for r in answers))==150
a=(at(commits[74][1])-at(reads[0][1])).total_seconds()
b=(at(commits[-1][1])-at(reads[75][1])).total_seconds()
e=lines('experiment')
def stamp(event):return at(next(l.split()[0] for l in e if ' '+event+' ' in l))
pause=(stamp('RESTART')-stamp('KILL')).total_seconds()
elapsed=(at(next(l.split()[0] for l in lines('sink') if 'ICEBERG 150 ' in l))-at(e[0].split()[0])).total_seconds()
lag=table('lag')
assert pause>=120 and all(int(r['group_lag'])==int(r['end'])-int(r['committed']) for r in lag)
assert all(int(r['committed'])==75 for r in lag if r['phase']=='pause')
print('active seconds',a,b,'speed',9000/(a+b),'pause',pause,'end-to-end seconds',elapsed,'speed',9000/elapsed)
print('max sampled lag',max(int(r['group_lag']) for r in lag))
for name in ['grade','work_format']:print(name,collections.Counter(x[name] for x in answers))
print('first/last answers',answers[0],answers[-1])
print('all IDs, order and offsets verified')
# Рисуем только реальные отсчёты журнала, время по горизонтали в секундах.
with open('report/lag.tex','w',encoding='utf8') as f:
    def emit(s):print(s,file=f)
    emit(r'\setlength{\unitlength}{1pt}\begin{picture}(420,134)')
    emit(r'\put(27,18){\rule{386pt}{.4pt}}\put(27,18){\rule{.4pt}{105pt}}')
    end=float(lag[-1]['elapsed'])
    for n in range(0,151,50):
        emit(r'\put(0,%d){\makebox(21,8)[r]{\small %s}}\put(24,%d){\rule{3pt}{.4pt}}'%(14+n*.7,n,18+n*.7))
    for n in range(0,int(end)+1,30):
        x=27+386*n/end
        emit(r'\put(%.2f,15){\rule{.4pt}{3pt}}\put(%.2f,2){\makebox(24,9){\small %s}}'%(x,x-12,n))
    points=[(27+386*float(r['elapsed'])/end,18+.7*int(r['group_lag'])) for r in lag]
    for (x,y),(u,v) in zip(points,points[1:]):
        if abs(x-u)<.2 and abs(y-v)<.2: continue
        emit(r'\qbezier(%.2f,%.2f)(%.2f,%.2f)(%.2f,%.2f)'%(x,y,(x+u)/2,(y+v)/2,u,v))
    for x,y in points:emit(r'\put(%.2f,%.2f){\rule{2pt}{2pt}}'%(x,y))
    emit(r'\put(170,79){\small Остановка сервиса}\end{picture}')



