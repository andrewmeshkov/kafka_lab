from pathlib import Path
import json,csv,hashlib,zipfile
from pyiceberg.catalog.sql import SqlCatalog
def catalog():
    return SqlCatalog('lake',uri='sqlite:///catalog.db',warehouse='warehouse')
def batch():
    c=catalog()
    # В Silver из ДЗ 6 нет описания. Выбираем ту же запись, что в silver.py.
    raw={}
    for x in c.load_table('bronze.jobs').scan().to_arrow().to_pylist():
        vid=int(x['url'].split('vacancyId=')[-1])
        key=(vid,x['created'])
        pos=x['source_file'],int(x['source_row'])
        if key not in raw or pos<raw[key][0]:raw[key]=(pos,x)
    from datetime import datetime
    texts={(vid,datetime.fromisoformat(d)):v[1] for (vid,d),v in raw.items()}
    silver=c.load_table('silver.java').scan().to_arrow().to_pylist()
    rows=sorted(silver,key=lambda j:(j['published'],j['id']),reverse=True)
    seen=set()
    unique=[]
    for i,x in enumerate(rows):
        v=texts[x['id'],x['published']]
        assert v['vacancy']==x['vacancy']
        desc=v['description']
        if desc in seen:continue
        seen.add(desc)
        unique.append(dict(vacancy_id=x['id'],name=x['vacancy'],description=desc,published=x['published'].isoformat(),rank=i+1))
    pick=unique[:150]
    assert len(set(x['vacancy_id'] for x in pick))==len(pick)==150
    print('silver',len(rows),'unique descriptions',len(unique),'selected',len(pick),'scanned',pick[-1]['rank'])
    for x in [pick[0],pick[-1]]:print(x['vacancy_id'],x['published'])
    return pick
if __name__=='__main__':
    if not Path('catalog.db').exists():
        with zipfile.ZipFile('Iceberg_Java_Tables.zip') as z:
            for n in z.namelist():
                if n=='catalog.db' or n.startswith('warehouse/'):z.extract(n)
    rows=batch()
    Path('batch.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
    with open('results/input.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['vacancy_id','published','rank_before_dedup','chars','description_sha256'])
        for x in rows:
            d=x['description']
            w.writerow([x['vacancy_id'],x['published'],x['rank'],len(d),hashlib.sha256(d.encode()).hexdigest()])

