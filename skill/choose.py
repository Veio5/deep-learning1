from descriptors import *
os.chdir('study')
Path('dock').mkdir(exist_ok=True)
data=pd.read_csv('library.csv',keep_default_na=False)
g=pd.read_csv('admet.csv')
cols=['HIA_Hou','hERG','AMES','CYP3A4_Veith','DILI']
p=data.merge(g[['id','key']+cols],on=['id','key'],how='left',validate='1:1')
assert p[p.status=='pass'][cols].notna().all().all()
p['primary']=p.status
for k,test in [('HIA',p.HIA_Hou<.5),('hERG',p.hERG>=.5),('AMES',p.AMES>=.5)]:
 p.loc[(p.status=='pass')&test,'status']=k
p=p.sort_values(['sim','id'],ascending=[False,True])
taken=set()
ids=[]
for lib in ['ChEMBL','BRICS']:
 g=p[(p.source==lib)&(p.status=='pass')]
 p.loc[g.index,'status']='same_core'
 q=g[~g.core.isin(taken)].drop_duplicates('core')
 p.loc[q.index,'status']='budget'
 for i,r in q.iterrows():
  m=Chem.AddHs(parse(r.key))
  if AllChem.EmbedMolecule(m,randomSeed=42)!=0:
   p.loc[i,'status']='failed'
   continue
  p.loc[i,'UFF']=AllChem.UFFOptimizeMolecule(m,maxIters=1000)
  m.SetProp('_Name',r.id)
  Chem.MolToMolFile(m,'dock/'+r.id+'.sdf')
  ids.append(r.id);taken.add(r.core)
  p.loc[i,'status']='dock'
  if len(ids)==(6 if lib=='ChEMBL' else 12):break
p.to_csv('decisions.csv',index=False)
sel=p.set_index('id').loc[ids].reset_index()
sel.to_csv('selected.csv',index=False)
print(pd.crosstab(p.status,p.source))
print(sel[['id','key','sim','DILI','CYP3A4_Veith']].to_string(index=False))
print(p[p.id=='CHEMBL186720'][['status','MLP','logS']+cols].to_string())

