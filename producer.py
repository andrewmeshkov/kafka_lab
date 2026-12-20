from common import *
p=Producer({**config,'enable.idempotence':True,'acks':'all'})
def delivered(err,msg):
    if err:raise RuntimeError(err)
    print(now(),msg.offset(),msg.key().decode(),flush=True)
rows=json.loads(Path('batch.json').read_text('utf8'))
assert len(rows)==len(set(x['description'] for x in rows))==150
assert not p.list_topics(timeout=20).topics['vacancies'].error
for row in rows:
    x={k:row[k] for k in ('vacancy_id','name','description')}
    x['sent_at']=now()
    p.produce('vacancies',key=str(x['vacancy_id']),value=json.dumps(x,ensure_ascii=False).encode(),on_delivery=delivered)
    p.poll(0)
    time.sleep(.025)
assert p.flush(60)==0
