from pathlib import Path
import json,subprocess,os,hashlib,shutil
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return Path(f).read_text(encoding='utf8')
from audit import verify
verified=verify()
files=['skill/screening-report/SKILL.md','skill/requirements.txt','experiment/counts.csv','experiment/metrics.csv','experiment/ranking.csv','experiment/poses.csv']
import csv,io
rows=list(csv.DictReader(io.StringIO(read(files[4]))))
facts=[' '.join(k+'='+r[k] for k in ('id','sim','CNNscore','CNNaffinity','sumRank','MMP','logP','TPSA')) for r in rows]+[read('experiment/threshold.csv')]
prompt='검산 완료 '+str(verified)+'\n'+'\n'.join(facts)+'\n'+read(files[2])+read(files[3])+read('experiment/control.csv')+read('experiment/comparison.csv')+read(files[0])
model='upstage/solar-pro4'
import tempfile
with tempfile.TemporaryDirectory() as tmp:
 os.environ["OPENCODE_CONFIG_CONTENT"]=json.dumps({"permission":{"*":"deny"}})
 r=subprocess.run([shutil.which('opencode'),'run','-m',model,'--format','json',prompt],capture_output=True,encoding='utf8',timeout=300,cwd=tmp)
events=[json.loads(line) for line in r.stdout.splitlines() if line.startswith('{')]
parts=[e['part']['text'] for e in events if e['type']=='text']
if not parts:raise RuntimeError(r.stderr[-500:]+str([e.get('error',{}).get('name') for e in events]))
raw=''.join(parts)
data=json.JSONDecoder().raw_decode(raw[raw.index('{'):])[0]
assert all(k in data for k in 'title target library filter models validation selection lead tradeoff limits sensitivity control'.split())
assert rows[0]['id'] in data['lead']
Path('report/solar.json').write_text(json.dumps(dict(model=model,input_sha256=hashlib.sha256(prompt.encode()).hexdigest(),raw=raw,body=data),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))

