import urllib.request as url, json,datetime
from pathlib import Path
out=[]
for field in ('max_completion_tokens','max_tokens'):
 for n in (1,5):
  args={'model':'qwen2.5:14b','messages':[{'role':'user','content':'Count from one to twenty in English words in one short line.'}],'stream':True,'temperature':0,'seed':17,'stream_options':{'include_usage':True},field:n}
  dest=url.Request('http://127.0.0.1:11434/v1/chat/completions',json.dumps(args).encode(),{'Content-Type':'application/json'})
  msg='';finish='';usage=None
  with url.urlopen(dest,timeout=100) as stream:
   for row in stream:
    if not row.startswith(b'data: ') or b'[DONE]' in row:continue
    data=json.loads(row[6:])
    if data['choices']:
     ch=data['choices'][0];msg+=ch['delta'].get('content','') or ''
     if ch.get('finish_reason'):finish=ch['finish_reason']
    if data.get('usage'):usage=data['usage']
  out.append(dict(request=args,at=datetime.datetime.now(datetime.timezone.utc).isoformat(),response=msg,stop=finish,usage=usage))
  print(field,n,finish,usage['completion_tokens'] if usage else len(msg),msg[:52],flush=True)
  Path('limits.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
