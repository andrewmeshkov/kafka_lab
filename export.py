from common import *
from prepare import catalog
from collections import Counter
import csv,hashlib
from jsonschema import Draft202012Validator,FormatChecker
from datetime import datetime
def replay(topic):
    schema=json.loads(Path('schemas',topic+'.json').read_text('utf8'))
    validate=Draft202012Validator(schema,format_checker=FormatChecker()).validate
    c=consumer('replay-lab7')
    tp=TopicPartition(topic,0,0)
    end=c.get_watermark_offsets(tp,timeout=20)[1]
    c.assign([tp])
    rows=[]
    deadline=time.monotonic()+90
    while c.position([tp])[0].offset<end:
        assert time.monotonic()<deadline
        m=c.poll(2)
        if m is None:continue
        if m.error():raise RuntimeError(m.error())
        row=json.loads(m.value())
        assert str(row['vacancy_id'])==m.key().decode()
        validate(row)
        rows.append(row)
    print(topic,'log_end',end,'messages',len(rows),'schema OK')
    c.close()
    return rows
a=replay('vacancies')
b=replay('answers')
db=catalog()
t=db.load_table('stream.answers')
rows=t.scan().to_arrow().to_pylist()
key=lambda x:x['vacancy_id']
selected=json.loads(Path('batch.json').read_text('utf8'))
assert [(key(x),x['name'],x['description']) for x in a]==[(key(x),x['name'],x['description']) for x in selected]
assert list(map(key,a))==list(map(key,b))
assert sorted(b,key=key)==sorted(rows,key=key)
ids=set(map(key,rows))
print('iceberg',len(rows),'unique',len(ids),'duplicates',len(rows)-len(ids),'missing',len(set(map(key,a))-ids),'extra',len(ids-set(map(key,a))))
assert len(rows)==len(ids)==150
print('namespaces',db.list_namespaces(),'snapshots',len(t.snapshots()))
for k in ['grade','work_format']:print(k,dict(Counter(x[k] for x in b)))
with open('results/answers.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=t.scan().to_arrow().column_names)
    w.writeheader()
    byid={key(r):r for r in rows}
    w.writerows(byid[key(x)] for x in a)
print('CSV sha256',hashlib.sha256(Path('results/answers.csv').read_bytes()).hexdigest())
print('first sent',a[0]['sent_at'],'last answered',b[-1]['answered_at'])
print('verified all fields of both topics, input order and sink')

