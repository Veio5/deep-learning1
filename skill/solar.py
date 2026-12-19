from pathlib import Path
import json,subprocess,os,hashlib,shutil
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return Path(f).read_text(encoding='utf8')
from facts112 import prompt as build
prompt=build()
model='upstage/solar-pro4'
import tempfile
for attempt in range(4):
 try:
  with tempfile.TemporaryDirectory() as tmp:
   os.environ["OPENCODE_CONFIG_CONTENT"]=json.dumps({"permission":{"*":"deny"}})
   r=subprocess.run([shutil.which('opencode'),'run','-m',model,'--format','json',prompt],capture_output=True,encoding='utf8',timeout=300,cwd=tmp)
  events=[json.loads(line) for line in r.stdout.splitlines() if line.startswith('{')]
  parts=[e['part']['text'] for e in events if e['type']=='text']
  if not parts:raise RuntimeError(r.stderr[-500:]+str([e.get('error',{}).get('name') for e in events]))
  raw=''.join(parts)
  data=json.JSONDecoder().raw_decode(raw[raw.index('{'):])[0]
  from facts112 import read
  ids=read('picks').id.tolist()
  assert set(data)==set('title target library selection models validation threshold control stability structure decision generation anomaly limits'.split())
  assert all(i in data['decision'] for i in ids)
  assert ids[0] in data['structure'] and ids[0] in data['stability']
  assert 'OHT' in data['target'] and not any(x in raw for x in ['스트라디올','결정트리','에스트라디올'])
  assert read('ranking').sort_values('riskRank').id.iloc[0] in data['stability']
  assert all(str(x) in data['generation'] for x in read('generation')[['graph','cores']].values.flatten())
  assert ids[1] in data['anomaly'] and '동점' in data['anomaly']
  assert any(x in data['validation'] for x in ['트리','Extra Trees','엑스트라'])
  assert '3ERT' in data['target'] and 'BRICS' in data['library']
  assert not any(k in raw for k in ['척추','차단하는 ER','활성형','무독성','치료 효과가 입증'])
  break
 except (ValueError,AssertionError,KeyError):
  if attempt==3:raise
Path('report/solar.json').write_text(json.dumps(dict(model=model,input_sha256=hashlib.sha256(prompt.encode()).hexdigest(),raw=raw,body=data),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))

