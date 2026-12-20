from backend import infer,priority
import json,csv,time,statistics
# Ручная оценка по явным условиям работы. Само упоминание офиса не задаёт режим.
labels={46235433:3,45449427:1,46785137:3,43734033:3,46772279:0,40872530:1,46376355:0,45654577:1,45177753:3,44818419:0,43113057:3,41108018:3,46523518:0,46363665:3,46772391:3,43957597:1,46622196:0,46371700:0,43957842:1,46785858:1}
def predict(x,split):
    t=x['description']
    chunks=[t[i:i+1000] for i in range(0,len(t),920)] if split else [t]
    start=time.perf_counter()
    a=[infer({'name':x['name'],'description':c},True)['work_format'] for c in chunks]
    return min(a,key=priority.index),time.perf_counter()-start,len(a)
rows=sorted(json.load(open('batch.json',encoding='utf8')),key=lambda x:-len(x['description']))[:20]
infer(rows[0],True)
result=[]
for x in rows:
    a,b=[],[]
    for i in range(5):
        for split in ([False,True] if i%2==0 else [True,False]):
            (b if split else a).append(predict(x,split))
    result.append([x['vacancy_id'],len(x['description']),b[0][2],priority[labels[x['vacancy_id']]],a[0][0],b[0][0],*[round(statistics.median(r[1] for r in arr)*1000,4) for arr in [a,b]]])
with open('results/long20.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['vacancy_id','chars','chunks','manual','whole','split','whole_ms','split_ms']);w.writerows(result)
t,u=[statistics.mean(r[i] for r in result) for i in [6,7]]
print('changed',sum(x[4]!=x[5] for x in result),'whole correct',sum(x[3]==x[4] for x in result),'split correct',sum(x[3]==x[5] for x in result),'whole ms',t,'split ms',u,'ratio',u/t)

