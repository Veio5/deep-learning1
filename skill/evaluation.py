from pathlib import Path
import os,math,numpy as np,pandas as pd
from rdkit import Chem,RDLogger
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
from sklearn.metrics import roc_auc_score,average_precision_score,mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
RDLogger.DisableLog('rdApp.*')
bace=Path('bace.csv').exists()
def read(n):return pd.read_csv(n+'.csv',keep_default_na=False)
def parse(x):
 m=Chem.MolFromSmiles(x)
 if m:return max(Chem.GetMolFrags(m,asMols=True),key=lambda z:z.GetNumHeavyAtoms())
def split(file,y,model,col='smiles'):
 d=pd.read_csv(file,encoding='latin1').dropna(subset=[y]).copy()
 d['m']=d[col].map(parse)
 d=d.dropna(subset=['m']).copy()
 d['key']=d.m.map(Chem.MolToSmiles)
 d=d.drop_duplicates('key').copy()
 d['core']=d.m.map(lambda m:MurckoScaffoldSmiles(mol=m))
 i,j=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(d,groups=d.core))
 assert not set(d.core.iloc[i])&set(d.core.iloc[j])
 t=read(model+'_test')
 assert set(t.key)==set(d.key.iloc[j]) and t.key.is_unique
 assert np.allclose(t.actual,d.set_index('key').loc[t.key,y])
 d['partition']='train';d.loc[d.index[j],'partition']='evaluation'
 d[['key','core','partition']].to_csv(model+'_split.csv',index=False)
 return t
a=read('audit')
s=split('delaney-processed.csv','measured log solubility in mols per litre','logS')
if bace:
 t=split('bace.csv','pIC50','MLP','mol')
 u=read('RF_test')
 assert t.key.equals(u.key) and np.allclose(t.actual,u.actual)
 tests={'MLP':(t.actual>=6,t.prediction),'RF':(t.actual>=6,u.prediction),'mean':(t.actual>=6,(t.prediction+u.prediction)/2),'minimum':(t.actual>=6,np.minimum(t.prediction,u.prediction))}
 b=split('BBBP.csv','p_np','BBB')
else:
 b=split('tox21.csv.gz','SR-MMP','MMP')
 tests={}
rows=[]
for name,(y,z) in list(tests.items())+[(('BBB' if bace else 'SR-MMP'),(b.actual,b.prediction))]:
 data=pd.DataFrame({'key':t.key if name in tests else b.key,'positive':y.astype(int),'score':z})
 data=data.sort_values(['score','key'],ascending=[False,True])
 k=math.ceil(len(y)*.05)
 hits=int(data.positive.iloc[:k].sum())
 data['top5']=np.arange(len(y))<k
 data.to_csv(name+'_ordered.csv',index=False)
 rows.append([name,len(y),int(y.sum()),y.mean(),roc_auc_score(y,z),average_precision_score(y,z),k,hits,hits/k/y.mean()])
df=pd.DataFrame(rows,columns=['model','n','positive','prevalence','ROC_AUC','AP','k','hits','EF5'])
df.to_csv('enrichment.csv',index=False)
print(df.round(4).to_string(index=False))
r=read('ranking');pose=read('poses')
out=a.merge(r[['id','CNNscore','CNNaffinity','Vina',('rankSum' if bace else 'sumRank')]].assign(order=np.arange(1,len(r)+1)),on='id',how='left')
out['Ro5']=sum((out[k]>v).astype(int) for k,v in [('MW',500),('logP',5),('HBD',5),('HBA',10)])
out['decision']=out.status.replace({'keep':'outside_budget','dock':'ranked'})
out.loc[out.order==1,'decision']='priority_for_testing'
out.to_csv('candidates.csv',index=False)
assert len(out)==out.id.nunique()==4200
print('first',out.loc[out.order==1,['id','Ro5']].to_dict('records'))
if bace:
 print('mean mae',mean_absolute_error(t.actual,(t.prediction+u.prediction)/2))
 print('training overlap with final',sum(out.loc[out.status=='dock','key'].isin(read('MLP_split').key)))

