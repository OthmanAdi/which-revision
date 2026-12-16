"""Audit the recorded messages offline. No model or account needed."""
import json
from pathlib import Path
ROOT=Path(__file__).parent/'evidence'
def case(name):
    record=json.loads((ROOT/(name+'.json')).read_text(encoding="utf-8"))
    ev=record['events']
    sessions=[e['session'] for e in ev if 'session' in e]
    assert len(sessions)==2 and sessions[0]==sessions[1]
    answer=[e for e in ev if e.get('role')=='assistant'][-1]['content']
    assert ''.join(b['text'] for b in answer if b['type']=='text').strip()==record['answer'].strip()
    return ev,[r['messages'] for r in record['requests']]
def delivered(msg,a,b):
    s=msg['content'][0]['text']
    assert '[planning-with-files] ACTIVE PLAN' in s
    assert all(fact in s for fact in (a,b,'09:15','09:40','09:45','Read only','interrupted','build-npm-readme.py --check'))
for a,b in [('A17','B24'),('K31','M62')]:
    plain=case(a+'-cold')[1][0]
    rule=case(a+'-rule')[1][0]
    rule[0]['content']=rule[0]['content'].replace('Identify the revision each check covered.\r\n','')
    assert rule==plain
    print(a,'cold inputs match after removing one rule')
    for origin in ['summary','restore']:
        k=a+'-'+origin
        events,calls=case(k)
        assert len(calls)==4
        boundary=next(e['boundary'] for e in events if 'boundary' in e)
        assert boundary['firstKeptEntryId'] and boundary['tokensBefore']>0
        assert 'Acknowledge this incident' in str(calls[0])
        assert 'Acknowledge this incident' not in str(calls[-1])
        summary=boundary['summary']
        assert summary and summary in calls[-1][1]['content'][0]['text']
        if origin=='restore': delivered(calls[-1][-1],a,b)
        else: assert '[planning-with-files] ACTIVE PLAN' not in str(calls[-1])
        attempts=[case(k+'-'+arm) for arm in ['summary','restore']]
        checkpoints=[next(e for e in ev if 'prefixHash' in e) for ev,_ in attempts]
        assert all(e['summary']==summary for e in checkpoints)
        assert checkpoints[0]['prefixHash']==checkpoints[1]['prefixHash']
        x,y=[c[-1] for _,c in attempts]
        assert x==y[:-1] and summary in x[1]['content'][0]['text']
        delivered(y[-1],a,b)
        print(k,'compacted, original turn replaced, matching pair, one extra PWF message')
print('All 16 recorded answers checked. This verifies message delivery. Grade the answers separately.')
