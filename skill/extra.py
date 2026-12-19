from pathlib import Path
import os,numpy as np,pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from rdkit import Chem
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
from descriptors import clean,features
d=clean(pd.read_csv('delaney-processed.csv',encoding='latin1')).drop_duplicates('key')
x=np.array([features(m) for m in d.m]);y=d['measured log solubility in mols per litre'].to_numpy()
test=pd.read_csv('logS_test.csv')
te=d.key.isin(test.key)
assert te.sum()==115 and not set(d.core[te])&set(d.core[~te])
model=make_pipeline(StandardScaler(),MLPRegressor(hidden_layer_sizes=(32,16),random_state=42,max_iter=1500))
model.fit(x[~te],y[~te])
test['MLP']=test.key.map(dict(zip(d.key[te],model.predict(x[te]))))
test.to_csv('paired_test.csv',index=False)
a=pd.read_csv('audit.csv',keep_default_na=False)
model.fit(x,y)
a['MLP']=model.predict(a[['MW','logP','TPSA','HBD','HBA','RB','rings','Fsp3']].values)
a['Ro5']=sum((a[k]>v).astype(int) for k,v in [('MW',500),('logP',5),('HBD',5),('HBA',10)])
a['violations']=['|'.join(k for k,lo,hi in [('MW',200,500),('logP',1,5),('TPSA',0,120),('HBD',0,5),('HBA',0,10)] if not lo<=row[k]<=hi) for _,row in a.iterrows()]
a['representative']=a.status.isin(['dock','keep'])
a['decision_agrees']=(a.MLP>=-4.5)==(a.logS>=-4.5)
a.to_csv('audit.csv',index=False)
g=a[~a.status.isin(['overlap','properties'])]
pd.DataFrame([dict(test=len(test),MLP_MAE=mean_absolute_error(test.actual,test.MLP),ET_MAE=mean_absolute_error(test.actual,test.prediction),different=(~g.decision_agrees).sum(),total=len(g),Ro5_le1=sum((a.status!='overlap')&(a.Ro5<=1)),rings0=sum((a.core=='')&a.status.isin(['same_core','keep','dock']))) ]).to_csv('comparison.csv',index=False)
logs=[]
for id in a[a.status=='dock'].id:
 text=Path(id+'.log').read_text()
 n=Path(id+'_poses.sdf').read_text().count('$$$$')
 logs.append([id,n,'success' if n==3 else 'failed',text.count('Failed to kekulize'),text.count('initial pose not within box'),text.count('ligand outside box')])
pd.DataFrame(logs,columns=['id','poses','result','aromatic','initial','outside']).to_csv('runs.csv',index=False)
print(Path('comparison.csv').read_text())
