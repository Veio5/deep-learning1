from descriptors import *
p=clean(pd.read_csv('Lipophilicity.csv').rename(columns={'CMPD_CHEMBLID':'id'}))
p[['MW','logP','TPSA','HBD','HBA','RB','rings','Fsp3']]=list(p.m.map(features))
p['status']=np.where(p.key.duplicated(),'duplicate','keep')
metrics=[]
for name,file,label in [('logS','delaney-processed.csv','measured log solubility in mols per litre'),('MMP','tox21.csv.gz','SR-MMP')]:
 d=clean(pd.read_csv(file,encoding='latin1').dropna(subset=[label])).drop_duplicates('key')
 p.loc[p.key.isin(d.key),'status']='overlap'
 tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(d,groups=d.core))
 model=(RandomForestClassifier if name=='MMP' else ExtraTreesRegressor)(n_estimators=160,random_state=42,n_jobs=4)
 def X(ms):return np.array([features(m)+([] if name=='logS' else list(gen.GetFingerprintAsNumPy(m))) for m in ms])
 def pred(x):return model.predict(x) if name=='logS' else model.predict_proba(x)[:,1]
 x=X(d.m);y=d[label].to_numpy()
 model.fit(x[tr],y[tr])
 z=pred(x[te])
 score=mean_absolute_error(y[te],z) if name=='logS' else roc_auc_score(y[te],z)
 base=mean_absolute_error(y[te],np.repeat(np.median(y[tr]),len(te))) if name=='logS' else .5
 metrics.append([name,len(tr),len(te),score,base,average_precision_score(y[te],z) if name=='MMP' else None,y[te].mean()])
 pd.DataFrame(dict(key=d.key.iloc[te],actual=y[te],prediction=z)).to_csv(name+'_test.csv',index=False)
 model.fit(x,y)
 p[name]=pred(X(p.m))
pd.DataFrame(metrics,columns=['model','train','test','score','baseline','AP','testMean']).to_csv('metrics.csv',index=False)
ref=gen.GetFingerprint(parse('CCC(=C(c1ccc(O)cc1)c1ccc(OCCN(C)C)cc1)c1ccccc1'))
p['sim']=p.m.map(lambda m:DataStructs.TanimotoSimilarity(ref,gen.GetFingerprint(m)))
p=p.sort_values(['sim','id'],ascending=[False,True])
for k,mask in [('properties',p.MW.between(200,500)&p.logP.between(1,5)&(p.TPSA<=120)&(p.HBD<=5)&(p.HBA<=10)),('solubility',p.logS>=-4.5),('toxicity',p.MMP<.2)]:
 p.loc[(p.status=='keep')&~mask,'status']=k
g=p[p.status=='keep']
p.loc[g[g.core.duplicated()].index,'status']='same_core'
for i,row in p[p.status=='keep'].iterrows():
 m=Chem.AddHs(row.m)
 if AllChem.EmbedMolecule(m,randomSeed=42)!=0:
  p.loc[i,'status']='failed'
  continue
 AllChem.UFFOptimizeMolecule(m)
 m.SetProp('_Name',row.id)
 Chem.MolToMolFile(m,row.id+'.sdf')
 p.loc[i,'status']='dock'
 if sum(p.status=='dock')==8:break
p.drop(columns=['exp','m']).to_csv('audit.csv',index=False)
print(p.status.value_counts(),p[p.status=='dock'][['id','key','sim']].to_string())
for prefix,out in [('ATOM','protein'),('HETATM','reference')]:
 Path(out+'.pdb').write_text(''.join(l for l in Path('3ERT.pdb').read_text().splitlines(True) if l.startswith(prefix) and l[21]=='A' and (prefix=='ATOM' or l[17:20]=='OHT') and l[16] in ' A')+'END\n')

