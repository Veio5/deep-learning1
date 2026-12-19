import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
"""Run in the pinned Python 3.12 environment."""
from pathlib import Path
import os,hashlib
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
import torch,pandas as pd
torch.set_num_threads(3)
from admet_ai import ADMETModel
from admet_ai.constants import DEFAULT_MODELS_DIR
model=ADMETModel(num_workers=0,include_physchem=False,drugbank_path=None)
a=pd.read_csv('study/library.csv')
# Include the historical shortlist for paired comparison, even when held back.
g=a[(a.status=='pass')|a.id.isin(pd.read_csv('ranking.csv').id)].copy()
print('inputs',len(g),flush=True)
pred=model.predict(smiles=g.key.tolist())
assert list(pred.index)==list(g.key)
pred.insert(0,'id',g.id.to_list())
pred.to_csv('study/admet.csv',index_label='key')
base=Path(DEFAULT_MODELS_DIR)
Path('study/model_hashes.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(base).as_posix()+'\n' for f in sorted(base.rglob('*')) if f.is_file()))
print(pred.columns.tolist())
