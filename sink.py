from common import *
from prepare import catalog
import pyarrow as pa
db=catalog()
db.create_namespace_if_not_exists('stream')
schema=pa.schema([('vacancy_id',pa.int64()),('grade',pa.string()),('work_format',pa.string()),('model',pa.string()),('answered_at',pa.string())])
t=db.load_table('stream.answers') if db.table_exists('stream.answers') else db.create_table('stream.answers',schema=schema)
seen=set(t.scan().to_arrow()['vacancy_id'].to_pylist())
c=consumer(sinkgroup);c.subscribe(['answers'])
print(now(),'existing',len(seen),flush=True)
pending={}
while len(seen)<150:
    m=c.poll(2)
    if m is None:continue
    if m.error():raise RuntimeError(m.error())
    row=json.loads(m.value())
    assert set(row)==set(schema.names)
    if row['vacancy_id'] not in seen:pending[row['vacancy_id']]=row
    if len(pending)>=5 or len(seen)+len(pending)==150:
        # После сбоя между записью и commit повторные ID пропускаются.
        t.append(pa.Table.from_pylist(list(pending.values()),schema=schema))
        seen.update(pending);pending.clear()
        c.commit(message=m,asynchronous=False)
        n=t.scan().count()
        print(now(),'ICEBERG',n,'offset',m.offset()+1,flush=True)
        Path('sink_count').write_text(str(n))
c.close()
