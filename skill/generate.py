import sys,hashlib,time
from pathlib import Path
import torch,pandas as pd
from rdkit import Chem,RDLogger,DataStructs
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
sys.path.insert(0,sys.argv[1])
from reinvent.models.reinvent.models.model import Model
RDLogger.DisableLog('rdApp.*')
F=Path(__file__).resolve().parents[1]/'experiment/final'
prior=Path(sys.argv[2])
assert hashlib.md5(prior.read_bytes()).hexdigest()=='75052d5e93b2470e9c6684d369704f5f'
torch.set_num_threads(2)
torch.manual_seed(42)
import uuid
from reinvent.models.reinvent.models.vocabulary import SMILESTokenizer
torch.serialization.add_safe_globals([uuid.UUID,SMILESTokenizer])
data=torch.load(prior,map_location='cpu',weights_only=True)
print(data.keys(),flush=True)
model=Model.create_from_dict(data,'inference',torch.device('cpu'))
training=pd.read_csv(F/'input.csv').key.tolist()
a=pd.read_csv(F.parent/'history/study/library.csv')
known=set(a.key);cores=set(a.core.dropna())
fp=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=1024)
refs=[fp.GetFingerprint(Chem.MolFromSmiles(k)) for k in training]
rows=[];losses=[]
def sample(arm):
 model.set_mode('inference');torch.manual_seed(77)
 seen=set()
 for i in range(4):
  _,strings,ll=model.sample(64)
  for j,sm in enumerate(strings):
   m=Chem.MolFromSmiles(sm) if sm and '.' not in sm else None
   key=Chem.MolToSmiles(m) if m else ''
   core=MurckoScaffoldSmiles(mol=m) if m else ''
   sim=max(DataStructs.BulkTanimotoSimilarity(fp.GetFingerprint(m),refs)) if m else None
   status='invalid' if not m else 'duplicate' if key in seen else 'known' if key in known else 'new'
   rows.append([arm,i*64+j,sm,key,core,status,bool(core and core not in cores),sim,float(ll[j])])
   seen.add(key)
 print(arm,len(seen),flush=True)
sample('prior')
model.set_mode('training')
opt=torch.optim.Adam(model.network.parameters(),lr=.0001)
for epoch in range(3):
 for i in range(0,len(training),16):
  opt.zero_grad()
  loss=model.likelihood_smiles(training[i:i+16]).mean()
  loss.backward();torch.nn.utils.clip_grad_norm_(model.network.parameters(),1.0);opt.step()
  losses.append([epoch,i,float(loss.detach())])
sample('tuned')
pd.DataFrame(losses,columns=['epoch','start','NLL']).to_csv(F/'loss.csv',index=False)
d=pd.DataFrame(rows,columns=['arm','index','smiles','key','core','status','new_core','similarity','NLL'])
d.to_csv(F/'generated.csv',index=False)
print(pd.crosstab(d.arm,d.status))

