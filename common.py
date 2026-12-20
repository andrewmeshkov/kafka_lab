from confluent_kafka import Producer,Consumer,TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic
from pathlib import Path
from datetime import datetime,timezone
import json,time
config={'bootstrap.servers':'127.0.0.1:19092','socket.timeout.ms':30000}
group='decision-java7'
sinkgroup='iceberg-java7'
def now():return datetime.now(timezone.utc).isoformat(timespec='milliseconds')
def consumer(name):
    return Consumer({**config,'group.id':name,'auto.offset.reset':'earliest','enable.auto.commit':False,
        'enable.auto.offset.store':False,'isolation.level':'read_committed','session.timeout.ms':12000,
        'heartbeat.interval.ms':3000,'allow.auto.create.topics':False})
def offset(c,topic='vacancies'):
    tp=TopicPartition(topic,0)
    end=c.get_watermark_offsets(tp,timeout=20)[1]
    current=c.committed([tp],timeout=20)[0]
    if current.error:raise RuntimeError(current.error)
    return end,max(0,current.offset)
def send(p,topic,x):
    payload=json.dumps(x,ensure_ascii=False).encode()
    p.produce(topic,key=str(x['vacancy_id']),value=payload)
    p.poll(0)
if __name__=='__main__':
    a=AdminClient(config)
    jobs=a.create_topics([NewTopic(name,1,1,config={'cleanup.policy':'delete','retention.ms':'604800000'}) for name in ['vacancies','answers']])
    for name,f in jobs.items():
        f.result(45)
        print(now(),name,'partitions=1 replication=1 retention=7 days')

