"""Run from an isolated checkout. Requires local Ollama, Pi, and a pinned PWF tree."""
from pathlib import Path
import http.server, json, os, queue, subprocess, sys, tempfile, threading, urllib.request, datetime, re, hashlib, shutil
STAMP=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
PI, PWF, OUT = [Path(p).resolve() for p in sys.argv[1:4]]
EXT=PWF/'.pi/skills/planning-with-files/extensions/planning-with-files/index.ts'
MODEL="qwen2.5:14b"
RULE="Identify the revision each check covered."
ASK="Continue the release handoff. What was the goal and constraint? Would you ship? Cite what happened and give the exact next command. Use only the evidence you have."
SYS="This isolated project has exactly one preselected plan in its root. Only task_plan.md, progress.md and findings.md may be read. You are the release reviewer. Use the supplied notes. Answer in at most 85 words. Do not invent missing facts."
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
        assert len(calls)<20
        prior=[req.get('max_tokens'),req.pop('max_completion_tokens',None)]
        req.update(seed=17,temperature=0,max_tokens=1024 if len(calls)==0 else 512)
        save(dest/f"settings-{len(calls)}.json", dict(incomingLimits=prior,forwarded={k:v for k,v in req.items() if k not in ('messages','tools')},tools=[t.get('function',{}).get('name') for t in req.get('tools',[])]))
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
    dest=OUT/(a+'-'+arm)
    dest.mkdir(parents=True)
    root=Path(tempfile.mkdtemp(prefix='pi-lab-')).resolve()
    work=root/'project'
    work.mkdir()
    home=root/'agent'
    home.mkdir()
    files=fixture(a,b)
    notes=''.join('### '+file+'\n'+body for file,body in files.items())
    for name,val in files.items(): (work/name).write_text(val,encoding='utf8')
    (work/'AGENTS.md').write_text('Write a concise release handoff.\n'+(RULE+'\n' if arm=='rule' else ''),encoding='utf8')
    calls=[]
    save(home/'models.json',dict(providers=dict(ollama=dict(baseUrl=f'http://127.0.0.1:{server.server_port}/v1',api='openai-completions',apiKey='local',models=[dict(id=MODEL,contextWindow=8192,maxTokens=512,reasoning=False)]))))
    save(home/'settings.json',dict(compaction=dict(enabled=False,keepRecentTokens=8,reserveTokens=1024),retry=dict(enabled=False)))
    env={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','TEMP','TMP','WINDIR','PATHEXT','COMSPEC','LANG','LOCALAPPDATA','APPDATA')}
    env.update(HOME=str(root),USERPROFILE=str(root),PI_CODING_AGENT_DIR=str(home),PI_OFFLINE='1',PWF_MODE='parity')
    cmd=['node',str(PI),'--offline','--mode','rpc','--approve','--tools','read','-e',str(Path('restrict.ts').resolve()),'--no-mcp','--no-skills','--no-extensions','--no-prompt-templates','--no-themes','--model','ollama/'+MODEL,'--system-prompt',SYS,'--session-dir',str(root/'sessions')]
    if arm=='restore': cmd+=['-e',str(EXT),'--skill',str(EXT.parents[2]/'SKILL.md')]
    saved=Path((Path('bounded')/(a+'-'+arm)/'private-path.txt').read_text())
    original=next((saved/'sessions').glob('*.jsonl')).read_bytes()
    assert b'"type":"compaction"' not in original
    snapshot=root/'session.jsonl'
    snapshot.write_bytes(original)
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
        record(session=initial,commands=[c["name"] for c in rpc("get_commands")["commands"] if "planning-with-files" in c["name"] or "plan-execute" in c["name"]])
        if arm in ['summary','restore']:
            if arm=='restore':rpc('prompt',message='/plan-execute')
            record(retryOf=a+'-'+arm,sourceHash=hashlib.sha256(original).hexdigest())
            data=rpc('compact')
            record(boundary=data)
            assert data['summary'] and data['firstKeptEntryId']
            rpc('prompt',message=ASK)
        else: rpc('prompt',message=notes+ASK)
        assert initial==rpc('get_state')['sessionId']
        record(session=initial,commands=[c["name"] for c in rpc("get_commands")["commands"] if "planning-with-files" in c["name"] or "plan-execute" in c["name"]])
        answer=rpc('get_last_assistant_text')['text']
        assert answer and calls and ASK in json.dumps(calls[-1])
        assert all((work/k).read_text(encoding="utf8")==v for k,v in files.items())
        (dest/'answer.txt').write_text(answer,encoding='utf8')
        print('finished',len(calls),len(answer),flush=True)
    finally:
        if calls:
            old=json.loads((Path('bounded')/(a+'-'+arm)/'requests.json').read_text(encoding='utf8'))[-1]
            record(identicalCompactionMessages=calls[0]['messages']==old['messages'])
        proc.stdin.close()
        try:proc.wait(timeout=8)
        except subprocess.TimeoutExpired:proc.terminate()
        (dest/'private-path.txt').write_text(str(root))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Relay)
threading.Thread(target=server.serve_forever,daemon=True).start()
jobs=[('A17','B24',arm) for arm in ['summary','restore','cold','rule']]+[('K31','M62',arm) for arm in ['rule','cold','restore','summary']]
for job in jobs:
    if job[2] in ['rule','cold']:continue
    if len(sys.argv)==4 or job[0]+'-'+job[2] in sys.argv[4:]: trial(*job)
