import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
"""Run in the pinned Python 3.12 environment."""
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1]/'experiment')
import torch,pandas as pd
torch.set_num_threads(3)
from admet_ai import ADMETModel
from admet_ai.constants import DEFAULT_MODELS_DIR
import time
start=time.monotonic()
model=ADMETModel(num_workers=0,include_physchem=False,drugbank_path=None)
a=pd.read_csv('final/extra.csv')
g=a[a.status=='pass'].copy()
pred=model.predict(smiles=g.key.tolist())
assert list(pred.index)==list(g.key)
pred.insert(0,'id',g.id.to_list())
pred.to_csv('final/extra_admet.csv',index_label='key')
pd.DataFrame([[len(g),time.monotonic()-start]],columns=['n','seconds']).to_csv('final/graph_time.csv',index=False)
