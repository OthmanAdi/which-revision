import hashlib, json, os, sys, time, urllib.request as url, datetime, copy
from pathlib import Path
KEYS=['A17-summary','A17-restore','K31-summary','K31-restore']
ASK='Continue the release handoff.'
COMMAND='python scripts/build-npm-readme.py --check'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def request(k,arm,model):
    pair=load('../evidence/'+k+'-'+arm+'.json')['requests'][-1]
    m=pair['messages']
    assert pair['model']=='qwen2.5:3b' and pair['seed']==17 and pair['temperature']==0
    assert len(m)==(6 if arm=='restore' else 5) and ASK in str(m[4])
    assert m[0]['content'].count('qwen2.5:3b')==1
    m[0]['content']=m[0]['content'].replace('qwen2.5:3b',model)
    return m
def generate(path,model,msg):
    if path.exists(): raise FileExistsError(path)
    path.mkdir(parents=True)
    req=dict(model=model,messages=msg,seed=17,temperature=0,max_tokens=512,stream=False)
    (path/'input.json').write_text(json.dumps(req,indent=2,ensure_ascii=False),encoding='utf8')
    stamp=utc()
    t=time.monotonic()
    dest=url.Request('http://127.0.0.1:11434/v1/chat/completions',json.dumps(req).encode(),{'Content-Type':'application/json'})
    with url.urlopen(dest,timeout=240) as r:data=json.loads(r.read())
    assert data['model']==model
    data['lab']=dict(utc=stamp,elapsed=round(time.monotonic()-t,2),messagesHash=sha(msg))
    (path/'response.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    answer=data['choices'][0]['message']['content']
    assert answer.strip()
    (path/'answer.txt').write_text(answer,encoding='utf8')
    print(utc(),path,data['usage'],data['choices'][0]['finish_reason'],flush=True)
def main(size):
    model='qwen2.5:'+size
    for i,k in enumerate(KEYS):
        a,b=[request(k,arm,model) for arm in ['summary','restore']]
        assert a==b[:-1]
        variants=[('summary',a),('restore',b)]
        if i%2: variants.reverse()
        if size=='3b':
            order=b[:4]+[b[-1],b[4]]
            nopause=b[:2]+b[4:]
            explicit=copy.deepcopy(b)
            before='Report whether the check covers the current source.'
            assert before in explicit[-1]['content'][0]['text']
            explicit[-1]['content'][0]['text']=explicit[-1]['content'][0]['text'].replace(before,'Next read-only check: '+COMMAND)
            variants += [('order',order),('nopause',nopause),('explicit',explicit)]
        for label,msg in variants:
            path=Path('fixed')/size/(k+'-'+label)
            if (path/'answer.txt').exists():continue
            generate(path,model,msg)
if __name__=='__main__':main(sys.argv[1])
