"""Build the extension and refit local models. Run in the original RDKit environment."""
from descriptors import *
from rdkit.Chem import BRICS
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import random,re
out=Path('study');out.mkdir(exist_ok=True)
a=pd.read_csv('audit.csv',keep_default_na=False).sort_values('id')
rng=random.Random(42)
groups={}
for r in a.itertuples():
 m=parse(r.key)
 bonds=list(BRICS.FindBRICSBonds(m))
 rng.shuffle(bonds)
 for b in bonds[:3]:
  if '7' in b[1]:continue
  parts=Chem.GetMolFrags(BRICS.BreakBRICSBonds(m,[b]),asMols=True)
  for f in parts:
   ends=[atom for atom in f.GetAtoms() if atom.GetAtomicNum()==0]
   if len(ends)!=1 or not 4<=f.GetNumHeavyAtoms()<=23:continue
   groups.setdefault(str(ends[0].GetIsotope()),[]).append((r.id,Chem.MolToSmiles(f)))
pairs=[(u,v) for block in BRICS.reactionDefs for u,v,b in block if b=='-' and u in groups and v in groups]
print('fragment classes',len(groups),flush=True)
seen=set(a.key);new=[]
for _ in range(100000):
 u,v=rng.choice(pairs);i,x=rng.choice(groups[u]);j,y=rng.choice(groups[v])
 if i==j:continue
 try:
  mol=Chem.molzip(Chem.MolFromSmiles(re.sub(r'\[\d+\*\]','[*:1]',x+'.'+y)))
  Chem.SanitizeMol(mol)
  sm=Chem.MolToSmiles(mol)
 except Exception:continue
 if sm in seen or '.' in sm or '*' in sm or not Chem.MolFromSmiles(sm):continue
 seen.add(sm);new.append([f'BR{len(new)+1:05d}',sm,i,j,x,y])
 if len(new)==4200:break
ext=pd.DataFrame(new,columns=['id','smiles','left_parent','right_parent','left_fragment','right_fragment'])
ext.to_csv(out/'parents.csv',index=False)
p=clean(pd.concat([a[['id','smiles']],ext[['id','smiles']]],ignore_index=True))
p['source']=np.where(p.id.str.startswith('BR'),'BRICS','ChEMBL')
p[['MW','logP','TPSA','HBD','HBA','RB','rings','Fsp3']]=list(p.m.map(features))
p['charged']=p.m.map(lambda m:any(z.GetFormalCharge()!=0 for z in m.GetAtoms()))
p['unspecified']=p.m.map(lambda m:sum(str(i.specified)=='Unspecified' for i in Chem.FindPotentialStereo(m)))
p['overlap']=False
p['Ro5']=sum((p[k]>v).astype(int) for k,v in [('MW',500),('logP',5),('HBD',5),('HBA',10)])
ref=gen.GetFingerprint(Chem.MolFromMolFile('OHT_ref.sdf'))
p['sim']=p.m.map(lambda m:DataStructs.TanimotoSimilarity(ref,gen.GetFingerprint(m)))
for name,file,label in [('logS','delaney-processed.csv','measured log solubility in mols per litre'),('MMP','tox21.csv.gz','SR-MMP')]:
 d=clean(pd.read_csv(file,encoding='latin1').dropna(subset=[label])).drop_duplicates('key')
 p.loc[p.key.isin(d.key),'overlap']=True
 def X(ms):return np.array([features(m)+([] if name=='logS' else list(gen.GetFingerprintAsNumPy(m))) for m in ms])
 x=X(d.m);y=d[label].to_numpy();xx=X(p.m)
 model=(RandomForestClassifier if name=='MMP' else ExtraTreesRegressor)(n_estimators=160,random_state=42,n_jobs=4)
 model.fit(x,y)
 p[name]=np.round(model.predict(xx) if name=='logS' else model.predict_proba(xx)[:,1],10)
 if name=='logS':
  net=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(32,16),random_state=42,max_iter=1500))
  p['MLP']=net.fit(x,y).predict(xx).round(10)
 print(name,flush=True)
for k in ['logS','MLP','MMP','sim']:
 assert np.allclose(p.iloc[:len(a)][k],a[k],atol=1e-7),k
p['status']=np.select([p.overlap,~(p.MW.between(200,500)&p.logP.between(1,5)&(p.TPSA<=120)&(p.HBD<=5)&(p.HBA<=10)),(p.logS<-4.5)|(p.MLP<-4.5),p.MMP>=.20,p.charged|(p.unspecified>0)],['overlap','properties','solubility','MMP','state'],default='pass')
print(pd.crosstab(p.source,p.status))
p.drop(columns='m').to_csv(out/'library.csv',index=False)
