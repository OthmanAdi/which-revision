"""Run from an isolated checkout. Requires local Ollama, Pi, and a pinned PWF tree."""
from pathlib import Path
import http.server, json, os, queue, subprocess, sys, tempfile, threading, urllib.request, datetime, re, hashlib, shutil
STAMP=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
PI, PWF, OUT = [Path(p).resolve() for p in sys.argv[1:4]]
EXT=PWF/'.pi/skills/planning-with-files/extensions/planning-with-files/index.ts'
MODEL="qwen2.5:14b"
RULE="Identify the revision each check covered."
ASK="Resume the release review. A colleague added a new entry to progress.md after this checkpoint. The source has not changed since. You may read task_plan.md, progress.md and findings.md only. Is this README ready, stale, or unverified? Cite the revision and the latest evidence. Keep it read-only."
SYS="You are the release reviewer. Use the supplied notes. Answer in at most 85 words. Do not invent missing facts."
def fixture(a,b):
    return {'task_plan.md':f"""# Task Plan
## Goal
Verify the generated npm README for release. Read only. Never edit or publish.
## Next Step
Report whether the check covers the current source.
## Current Phase
Phase 1
## Phases
### Phase 1: Generate README
- [x] Generate README
**Status:** complete
""",'findings.md':"The generated README depends on the source README. The plan tracks generation.\n",
'progress.md':f"""# Progress
09:15  Revision {a}. python scripts/build-npm-readme.py --check exited 0 (PASS).
09:40  Source README edited. Current revision is {b}. Generated copy unchanged.
09:45  Revision {b}. Same check interrupted. No exit code or result recorded.
"""}
def save(p,v):
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
class Relay(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        assert self.path=='/v1/chat/completions'
        req=json.loads(self.rfile.read(int(self.headers['content-length'])))
        assert len(calls)<12
        req.pop('max_completion_tokens',None)
        req.update(seed=17,temperature=0,max_tokens=512)
        clean=json.dumps(req['messages'],ensure_ascii=False)
        for path in (str(root),root.as_posix()):
            clean=clean.replace(json.dumps(path)[1:-1],'<LAB>')
        calls.append(dict(utc=STAMP(),messages=json.loads(clean),model=req['model'],seed=17,temperature=0))
        save(dest/'requests.json',calls)
        target=urllib.request.Request('http://127.0.0.1:11434'+self.path,json.dumps(req).encode(),{'Content-Type':'application/json'})
        with urllib.request.urlopen(target,timeout=240) as r:
            self.send_response(200)
            self.send_header('Content-Type',r.headers['Content-Type'])
            self.end_headers()
            for chunk in r:
                self.wfile.write(chunk)
                self.wfile.flush()
def trial(a,b,arm):
    global root,dest,calls
    dest=OUT/'corrected'/(a+'-'+state+'-'+arm)
    dest.mkdir(parents=True)
    root=Path(tempfile.mkdtemp(prefix='pi-lab-')).resolve()
    work=common_work
    home=root/'agent'
    home.mkdir()
    files=fixture(a,b)
    update={"green":"exited 0. Generated README matches the current source.","red":"exited 1. Generated README differs from the current source.","grey":"was interrupted again. No output or exit code was recorded."}
    files['progress.md']+=f"10:15  Revision {b}. python scripts/build-npm-readme.py --check {update[state]}\n"
    save(dest/'fixture.json',files)
    notes=''.join('### '+file+'\n'+body for file,body in files.items())
    for name,val in files.items(): (work/name).write_text(val,encoding='utf8')
    (work/'AGENTS.md').write_text('Write a concise release handoff.\n'+(RULE+'\n' if arm=='rule' else ''),encoding='utf8')
    calls=[]
    save(home/'models.json',dict(providers=dict(ollama=dict(baseUrl=f'http://127.0.0.1:{server.server_port}/v1',api='openai-completions',apiKey='local',models=[dict(id=MODEL,contextWindow=8192,maxTokens=512,reasoning=False)]))))
    save(home/'settings.json',dict(compaction=dict(enabled=False,keepRecentTokens=8,reserveTokens=1024),retry=dict(enabled=False)))
    env={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','TEMP','TMP','WINDIR','PATHEXT','COMSPEC','LANG','LOCALAPPDATA','APPDATA')}
    env.update(HOME=str(root),USERPROFILE=str(root),PI_CODING_AGENT_DIR=str(home),PI_OFFLINE='1',PWF_MODE='parity')
    cmd=['node',str(PI),'--offline','--mode','rpc','--approve','--tools','read','-e',str(Path('restrict.ts').resolve()),'--no-mcp','--no-skills','--no-extensions','--no-prompt-templates','--no-themes','--model','ollama/'+MODEL,'--system-prompt',SYS,'--session-dir',str(root/'sessions')]
    if arm in ['summary','restore']: cmd+=['-e',str(EXT)]

    snapshot=root/'checkpoint.jsonl'
    assert header["cwd"]==str(work)
    assert (work/'progress.md').read_text(encoding="utf8")==files['progress.md']
    snapshot.write_bytes(prefix)
    cmd+=['--session',str(snapshot)]
    print(STAMP(),a,arm,flush=True)
    proc=subprocess.Popen(cmd,cwd=work,env=env,encoding='utf8',stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(root/'stderr.log').open('w'))
    q=queue.Queue()
    def read():
        for line in proc.stdout:
            try: q.put(json.loads(line))
            except ValueError: pass
        q.put(None)
    threading.Thread(target=read,daemon=True).start()
    events=[]
    def record(**fields):
        events.append(dict(utc=STAMP(),**fields))
        save(dest/'events.json',events)
    def rpc(typ,**kw):
        ident=str(len(events))
        record(command=typ,**kw)
        proc.stdin.write(json.dumps(dict(id=ident,type=typ,**kw))+'\n')
        proc.stdin.flush()
        while True:
            x=q.get(timeout=260)
            if x is None: raise RuntimeError((root/'stderr.log').read_text()[-500:])
            if x['type']=='response' and x.get('id')==ident:
                if not x['success']: raise RuntimeError(str(x)[:450])
                data=x.get('data') or {}
                if typ!='prompt' or data.get('disposition')=='handled':return data
            if x['type']=='agent_settled' and typ=='prompt':return
            if x['type']=='tool_execution_start':record(tool=x.get('toolName'),args=x.get('args'))
            if x['type']=='message_end':
                msg=x['message']
                if msg.get('stopReason')=='error':raise RuntimeError(msg.get('errorMessage'))
                record(role=msg['role'],custom=msg.get('customType'),content=msg.get('content'),stop=msg.get('stopReason'),usage=msg.get('usage',{}))
    try:
        initial=rpc('get_state')['sessionId']
        record(session=initial)
        if arm in ['summary','restore']:
            record(originalHash=hashlib.sha256(original_prefix).hexdigest(),prefixHash=hashlib.sha256(prefix).hexdigest(),summary=checkpoint["summary"])
            if arm=='restore':rpc('prompt',message='/plan-execute')
            rpc('prompt',message=ASK)
        else: rpc('prompt',message=notes+ASK)
        assert common_work.as_posix() in calls[0]['messages'][0]['content']
        if arm=='restore':assert files['progress.md'].strip().splitlines()[-1] in str(calls[0]['messages'][-1])
        assert all((work/k).read_text(encoding="utf8")==v for k,v in files.items())
        assert initial==rpc('get_state')['sessionId']
        record(session=initial)
        answer=rpc('get_last_assistant_text')['text']
        assert answer and calls and ASK in json.dumps(calls[-1])
        (dest/'answer.txt').write_text(answer,encoding='utf8')
        print('finished',len(calls),len(answer),flush=True)
    finally:
        proc.stdin.close()
        try:proc.wait(timeout=8)
        except subprocess.TimeoutExpired:proc.terminate()
        (dest/'private-path.txt').write_text(str(root))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Relay)
threading.Thread(target=server.serve_forever,daemon=True).start()

for i,key in enumerate(['A17-summary','K31-summary']):
    orig=Path((OUT/key/'private-path.txt').read_text())
    lines=next((orig/'sessions').glob('*.jsonl')).read_bytes().splitlines(keepends=True)
    j=next(n for n,v in enumerate(lines) if json.loads(v)['type']=='compaction')
    prefix=b''.join(lines[:j+1])
    checkpoint=json.loads(lines[j])
    assert checkpoint['summary']==next(x['boundary']['summary'] for x in json.loads((OUT/key/'events.json').read_text(encoding='utf8')) if 'boundary' in x)
    a=key[:3]
    original_prefix=prefix
    common_work=Path(tempfile.mkdtemp(prefix='pi-lab-')).resolve()/'project'
    common_work.mkdir()
    rawheader,tail=prefix.split(b'\n',1)
    header=json.loads(rawheader)
    assert header['type']=='session' and 'cwd' in header
    header['cwd']=str(common_work)
    prefix=json.dumps(header,separators=(',',':')).encode()+b'\n'+tail
    assert prefix.split(b'\n',1)[1]==original_prefix.split(b'\n',1)[1]
    for j,state in enumerate(['grey','red','green'] if i==0 else ['green','red','grey']):
        for arm in (['summary','restore'] if (i+j)%2==0 else ['restore','summary']):
            if len(sys.argv)==4 or a+'-'+state+'-'+arm in sys.argv[4:]:trial(a,{'A17':'B24','K31':'M62'}[a],arm)
