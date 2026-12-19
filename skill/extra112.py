"""Build the extension and refit local models. Run in the original RDKit environment."""
from descriptors import *
from rdkit.Chem import BRICS
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import time
out=Path('../final')
g=pd.read_csv(out/'generated.csv')
p=clean(g[g.status=='new'].copy())
p['id']=[f'R{i:04}' for i in range(len(p))]
p['source']=p.arm
times=[]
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
 start=time.monotonic()
 model.fit(x,y)
 p[name]=np.round(model.predict(xx) if name=='logS' else model.predict_proba(xx)[:,1],10)
 times.append([name,len(d),len(p),time.monotonic()-start])
 if name=='logS':
  start=time.monotonic()
  net=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(32,16),random_state=42,max_iter=1500))
  p['MLP']=net.fit(x,y).predict(xx).round(10)
  times.append(["MLP",len(d),len(p),time.monotonic()-start])
 print(name,flush=True)
p['status']=np.select([p.overlap,~(p.MW.between(200,500)&p.logP.between(1,5)&(p.TPSA<=120)&(p.HBD<=5)&(p.HBA<=10)),(p.logS<-4.5)|(p.MLP<-4.5),p.MMP>=.20,p.charged|(p.unspecified>0)],['overlap','properties','solubility','MMP','state'],default='pass')
print(pd.crosstab(p.source,p.status))
p.drop(columns='m').to_csv(out/'extra.csv',index=False)

pd.DataFrame(times,columns=['model','train','predicted','seconds']).to_csv(out/'timing.csv',index=False)
