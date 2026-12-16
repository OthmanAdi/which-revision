from fixed import *
rule="When the summary and project log disagree, prefer the dated check records. Tie each check to its input revision and quote only a verification command you can find in the evidence."
for i,key in enumerate(KEYS):
 for arm in (['restore','summary'] if i%2==0 else ['summary','restore']):
  path=Path("repair")/(key+"-"+arm)
  if (path/'answer.txt').exists():continue
  msg=request(key,arm,'qwen2.5:14b')
  old=msg[0]['content']
  assert old.count('Write a concise release handoff.\r\n')==1
  msg[0]['content']=old.replace('Write a concise release handoff.\r\n','Write a concise release handoff.\r\n'+rule+'\r\n')
  generate(path,'qwen2.5:14b',msg)
