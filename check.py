from prepare import catalog,batch
from pathlib import Path
import csv,collections,hashlib
from jsonschema import Draft202012Validator,FormatChecker
import json
t=catalog().load_table('stream.answers')
a=t.scan().to_arrow().to_pylist()
schema=json.loads(Path('schemas/answers.json').read_text('utf8'))
v=Draft202012Validator(schema,format_checker=FormatChecker())
with open('results/answers.csv',encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f)
    assert reader.fieldnames==list(schema['properties'])==t.scan().to_arrow().column_names
    rows=list(reader)
for x in rows:
    x['vacancy_id']=int(x['vacancy_id'])
    v.validate(x)
key=lambda x:x['vacancy_id']
assert sorted(rows,key=key)==sorted(a,key=key)
assert len(rows)==len(set(map(key,a)))==150
assert list(map(key,rows))==list(map(key,batch()))
print('OK: 150 unique IDs, all columns and every value equal. Input order confirmed.')
print('snapshots:',len(t.snapshots()))

