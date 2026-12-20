import json,re,time,html
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import urllib.request
from datetime import datetime,timezone
MODEL='regex-java-v1'
URL='http://127.0.0.1:18707/'
def clean(t):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',t)).lower().replace('ё','е').split())
def grade(name,text):
    # Сначала смотрим заголовок, чтобы не спутать требования с описанием коллег.
    for s in (name,text):
        for level,p in [('lead',r'\b(?:lead|team[ -]?lead|техлид\w*|тим[ -]?лид\w*|ведущ\w*|руководител\w* (?:команд|групп)\w*)\b'),
                        ('senior',r'\b(?:senior|sr|сеньор\w*|синьор\w*|старш\w*)\b'),
                        ('middle',r'\b(?:middle|mid|мидл\w*|миддл\w*)\b'),
                        ('junior',r'\b(?:junior|jr|джун\w*|младш\w*|стажер\w*|intern)\b')]:
            if re.search(p,s):return level
    return 'unknown'
priority=['гибрид','удалённо','офис','не указано']
def work(s):
    if re.search(r'\b(?:гибрид\w*|hybrid|частично удаленн\w*|partially remote|смешанн\w* (?:график|формат))',s):return priority[0]
    s=re.sub(r'(?:без|нет|не предусматриваем) удален\w*|удален\w* (?:нет|невозможн\w*|не предусмотрен\w*)',' ',s)
    if re.search(r'\b(?:удален\w*|дистанционн\w*|remote(?! developers)|из дома|work from home|wfh)\b',s):return priority[1]
    if re.search(r'\b(?:офис\w*|office|on[- ]?site)\b',s):return priority[2]
    return priority[3]
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        x=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        name,text=clean(x['name']),clean(x['description'])
        if self.path=='/classify':time.sleep(1.0)
        data=json.dumps(dict(grade=grade(name,text),work_format=work(name+' '+text),model=MODEL)).encode()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self,*a):pass
def infer(x,bench=False):
    req=urllib.request.Request(URL+('bench' if bench else 'classify'),json.dumps(x,ensure_ascii=False).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=12) as res:return json.load(res)
if __name__=='__main__':
    print('regex-java-v1 /classify delay 1.0 s; /bench no delay',flush=True)
    ThreadingHTTPServer(('127.0.0.1',18707),Handler).serve_forever()

