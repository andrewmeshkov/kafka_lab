from common import *
from backend import infer
import sys
p=Producer({**config,'transactional.id':'java7-decisions','transaction.timeout.ms':45000})
p.init_transactions(60)
c=consumer(group)
print('START',now(),'end/committed',offset(c),flush=True)
c.subscribe(['vacancies'])
while True:
    m=c.poll(2)
    if m is None:continue
    if m.error():raise RuntimeError(m.error())
    x=json.loads(m.value())
    print('READ',now(),m.offset(),x['vacancy_id'],flush=True)
    ans={'vacancy_id':x['vacancy_id'],**infer(x),'answered_at':now()}
    # Публикация ответа и смещение входа фиксируются в одной транзакции.
    p.begin_transaction()
    send(p,'answers',ans)
    p.send_offsets_to_transaction([TopicPartition('vacancies',0,m.offset()+1)],c.consumer_group_metadata(),30)
    p.commit_transaction(45)
    print('COMMIT',now(),m.offset()+1,x['vacancy_id'],flush=True)
    if m.offset()==74 and '--barrier' in sys.argv:
        Path('checkpoint').write_text(now())
        while True:time.sleep(.1)
    if m.offset()==149:break
c.close()
