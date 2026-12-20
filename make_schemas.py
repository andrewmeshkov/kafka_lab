from pathlib import Path
import json
id_={'type':'integer','minimum':1}
stamp={'type':'string','format':'date-time'}
text={'type':'string'}
def schema(name,props):
 d={'$schema':'https://json-schema.org/draft/2020-12/schema','title':name,'type':'object','additionalProperties':False,'properties':props,'required':list(props)}
 Path('schemas',name+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
schema('vacancies',dict(vacancy_id=id_,name=text,description=text,sent_at=stamp))
schema('answers',dict(vacancy_id=id_,grade={'type':'string','enum':['junior','middle','senior','lead','unknown']},work_format={'type':'string','enum':['офис','гибрид','удалённо','не указано']},model=text,answered_at=stamp))

