from pathlib import Path
import json,subprocess,os,hashlib,shutil
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return Path(f).read_text(encoding='utf8')
from evidence import prompt as build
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
  assert set(data)==set( 'title target library models validation selection lead tradeoff limits sensitivity stability control'.split())
  from audit import verify
  from audit import read as csv
  assert '다른 구조를 선호' not in data['selection']
  import re
  assert re.search('중복.{0,6}제거(하|했|된|한|후|해|되|를 수행)',data['library'])
  assert '중복 제거와' not in data['library']
  assert verify() in data['lead'] and '에스터' in data['lead']
  assert '유방암' in data['target'] and 'ERα' in data['target']
  assert 'BRICS' in data['library'] and '3ERT' in data['target']
  assert csv('ranking').query('DILI<0.5').id.iloc[0] in data['tradeoff']
  assert 'ERα' in data['title'] and '유방암' in data['title']
  assert not any(bad in raw for bad in ['BENZ','서술한다','추측하지','누락하지','과장하지','활성형','벤질','포켓 내','효능과 안전성','명시한다','척추','차단하는 ER','수가 줄였다'])
  break
 except (ValueError,AssertionError,KeyError):
  if attempt==3:raise
Path('report/solar.json').write_text(json.dumps(dict(model=model,input_sha256=hashlib.sha256(prompt.encode()).hexdigest(),raw=raw,body=data),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))

