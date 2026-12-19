from pathlib import Path
import pandas as pd,numpy as np,os,hashlib
from rdkit import Chem
from rdkit.Chem import rdMolAlign
root=Path(__file__).resolve().parents[1]
E=root/'experiment/history'
S=E/'study'
def read(n):return pd.read_csv(S/(n+'.csv'),keep_default_na=False,na_values=[''])
def rank(d):
 a=d.groupby('id')[['CNNscore','CNNaffinity','energy']].median()
 a['sumRank']=a.iloc[:,:2].rank(ascending=False).sum(axis=1)
 a=a.reset_index().sort_values(['sumRank','CNNscore','id'],ascending=[True,False,True])
 a['order']=range(1,len(a)+1)
 return a
def compile_data():
 p=read('library')
 assert len(p)==p.id.nunique()==p.key.nunique()
 parents=read('parents')
 assert (parents.left_parent!=parents.right_parent).all()
 assert set(parents.id)==set(p[p.source=='BRICS'].id)
 assert set(parents.left_parent)|set(parents.right_parent)<=set(p[p.source=='ChEMBL'].id)
 sets=[]
 for name in ['logS','MMP']:
  t=read('../'+name+'_split')
  assert t.fillna({'core':''}).groupby('core').partition.nunique().max()==1
  sets.extend(t.key)
 assert p.overlap.equals(p.key.isin(sets))
 base=~p.overlap&p.MW.between(200,500)&p.logP.between(1,5)&(p.TPSA<=120)&(p.HBD<=5)&(p.HBA<=10)
 stable=~p.charged&(p.unspecified==0)
 sens=[]
 for way in ['both','logS','MLP']:
  for s in [-5,-4.5,-4]:
   for m in [.15,.20,.25]:
    sel=base&stable&(p.MMP<m)&(p[['logS','MLP'] if way=='both' else [way]].min(axis=1)>=s)
    sens.append([way,s,m,int(sel.sum())])
 g=read('admet')
 old=read('../ranking')
 assert set(g.id)==set(p[p.status=='pass'].id)|set(old.id)
 a=p.merge(g,on=['id','key'],how='left',validate='1:1')
 q=read('decisions').set_index('id').loc[a.id].reset_index()
 stages=[~p.overlap,base,(p.logS>=-4.5)&(p.MLP>=-4.5),p.MMP<.2,stable,a.HIA_Hou>=.5,a.hERG<.5,a.AMES<.5]
 mask=pd.Series(True,index=p.index)
 flow=[]
 for n,f in zip(['입력','중복 제외','물성','용해도','SR-MMP','전하·입체','HIA','hERG','AMES'],[True]+stages):
  mask &= f
  flow.append([n,*[int((mask&(a.source==lib)).sum()) for lib in ['ChEMBL','BRICS']]])
  if n=='전하·입체':assert mask.equals(p.status=='pass')
 assert mask.equals(q.status.isin(['dock','budget','same_core','failed']))
 reason=np.select([~f for f in stages],['overlap','properties','solubility','MMP','state','HIA','hERG','AMES'],default='pass')
 assert (reason[~mask]==q.status[~mask]).all()
 ids=read('selected').id.tolist()
 pick=[]
 for lib in ['ChEMBL','BRICS']:
  pool=a[mask&(a.source==lib)&~a.core.isin(a[a.id.isin(pick)].core)]
  pick+=pool.sort_values(['sim','id'],ascending=[False,True]).drop_duplicates('core').head(6).id.tolist()
 assert pick==ids and set(ids)==set(q[q.status=='dock'].id)
 flow.append(['GNINA',*[sum(i.startswith(s) for i in ids) for s in ['CHEM','BR']]])
 a['decision']=q.status
 runs=pd.concat([read('runs'),read('control_runs')])
 assert (runs.returncode==0).all() and (runs.poses==3).all()
 assert sorted(zip(runs.id,runs.seed))==sorted((i,j) for i in ids+['OHT'] for j in [42,137,2026])
 ref=Chem.MolFromMolFile(str(E/'OHT_ref.sdf'))
 box=ref.GetConformer().GetPositions()
 rows=[]
 for r in runs.itertuples():
  f=S/'dock'/f'{r.id}_{r.seed}.sdf'
  mols=list(Chem.SDMolSupplier(str(f),sanitize=r.id=='OHT'))
  assert len(mols)==3
  for j,mol in enumerate(mols):
   xyz=mol.GetConformer().GetPositions()[[z.GetIdx() for z in mol.GetAtoms() if z.GetAtomicNum()>1]]
   inside=bool(((xyz>=box.min(0)-6)&(xyz<=box.max(0)+6)).all())
   rows.append([r.id,r.seed,j+1,*[mol.GetDoubleProp(k) for k in ('CNNscore','CNNaffinity','minimizedAffinity')],rdMolAlign.CalcRMS(mol,ref) if r.id=='OHT' else np.nan,inside])
 d=pd.DataFrame(rows,columns=['id','seed','pose','CNNscore','CNNaffinity','energy','RMSD','in_bounds'])
 refd=d[d.id=='OHT']
 assert np.allclose(refd.RMSD,read('redock').rmsd)
 assert refd[refd.pose==1].RMSD.median()<=2
 first=d[(d.pose==1)&(d.id!='OHT')]
 b=rank(first)
 for seed in sorted(first.seed.unique()):
  b=b.merge(rank(first[first.seed==seed])[['id','order']].rename(columns={'order':'seed'+str(seed)}))
 c=a.merge(b,how='left',on='id',validate='1:1').sort_values('order')
 return dict(candidates=c,ranking=c.head(len(ids)),history=old[['id']].merge(c),poses=d,flow=pd.DataFrame(flow,columns=['stage','ChEMBL','BRICS']),sensitivity=pd.DataFrame(sens,columns=['mode','threshold','MMP','count']))
def verify():
 for k,d in compile_data().items():
  pd.testing.assert_frame_equal(read(k),d.reset_index(drop=True),check_dtype=False,rtol=1e-8,atol=1e-9)
 return read('ranking').id.iloc[0]
if __name__=='__main__':
 import sys
 if '--build' in sys.argv:
  for k,d in compile_data().items():d.to_csv(S/(k+'.csv'),index=False)
 print(verify())
