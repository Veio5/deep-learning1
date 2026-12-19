from pathlib import Path
import pandas as pd,numpy as np,sys
from rdkit import Chem,RDLogger
RDLogger.DisableLog('rdApp.warning')
E=Path(__file__).resolve().parents[1]/'experiment'
F=E/'final'
cols=['id','key','source','core','MW','logP','TPSA','HBD','HBA','sim','logS','MLP','MMP','HIA_Hou','hERG','AMES','CYP3A4_Veith','DILI']
seeds=[42,137,2026,777,314]
def read(n):return pd.read_csv(F/(n+'.csv'))
def raw(ids,ss,folder='dock'):
 box=Chem.MolFromMolFile(str(E/'history/OHT_ref.sdf')).GetConformer().GetPositions()
 rows=[]
 for i in ids:
  for s in ss:
   path=F/folder/f'{i}_{s}.sdf'
   ms=list(Chem.SDMolSupplier(str(path),sanitize=False,removeHs=False))
   assert len(ms)==3 and all(ms),path
   for j,m in enumerate(ms):
    assert m.GetProp('_Name').strip()==i
    xyz=m.GetConformer().GetPositions()[[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()>1]]
    inside=((xyz>=box.min(0)-6)&(xyz<=box.max(0)+6)).all()
    rows.append([i,s,j+1,*[m.GetDoubleProp(k) for k in ['CNNscore','CNNaffinity','minimizedAffinity']],inside])
 return pd.DataFrame(rows,columns=['id','seed','pose','score','aff','energy','inside'])
def initial():
 a=pd.read_csv(E/'history/study/candidates.csv')
 p=a[a.decision.isin(['dock','budget','same_core'])&(a.DILI<.5)&(a.CYP3A4_Veith<.5)][cols].sort_values('id').reset_index(drop=True)
 pd.testing.assert_frame_equal(p,read('input')[cols])
 d=raw(p.id,[42])
 x=p.merge(d[d.pose==1],on='id')
 x['rankSum']=x[['score','aff']].rank(ascending=False).sum(axis=1)
 x=x.sort_values(['rankSum','score','id'],ascending=[True,False,True])
 return d,x,x[cols].head(12)
def rank(t):
 return t[['score','aff']].rank(ascending=False).mean(axis=1)
def calc():
 d,x,top=initial()
 out=dict(screen=x,top=top)
 if '--first' in sys.argv:return out
 d=pd.concat([d,raw(top.id,seeds[1:])],ignore_index=True)
 out['allposes']=d
 b=d[(d.pose==1)&d.id.isin(top.id)].copy()
 b['rank']=b.groupby('seed')[['score','aff']].rank(ascending=False).mean(axis=1)
 out['per_seed']=b
 u=top.set_index('id').join(b.groupby('id')[['score','aff','energy']].median())
 u['sd_aff']=b.groupby('id').aff.std()
 u['meanRank']=b.groupby('id')['rank'].mean()
 u['medianRank']=rank(u)
 u['riskRank']=.8*u.meanRank+.2*u.DILI.rank()
 for s in seeds:
  u['drop'+str(s)]=b[b.seed!=s].groupby('id')['rank'].mean()
 u=u.reset_index().sort_values(['meanRank','score','id'],ascending=[True,False,True])
 for k in ['medianRank','riskRank']+['drop'+str(s) for s in seeds]:
  u[k]=u.sort_values([k,'score','id'],ascending=[True,False,True])[k].rank(method='first')
 out['ranking']=u
 out['picks']=u.drop_duplicates('core').head(3).reset_index(drop=True)
 out['master']=x.merge(u[['id','meanRank']],how='left',on='id').merge(out['picks'][['id']].assign(priority=[1,2,3]),how='left',on='id')
 return out
def verify():
 out=calc()
 for k,v in out.items():pd.testing.assert_frame_equal(v.reset_index(drop=True),read(k),check_dtype=False,rtol=1e-9,atol=1e-10)
 if 'picks' in out:
  runs=pd.concat([read('first'),read('repeat')])
  assert len(runs)==160 and (runs.code==0).all() and (runs.poses==3).all()
  assert set(zip(runs.id,runs.seed))==set(zip(out['allposes'].id,out['allposes'].seed))
  assert out['picks'].core.nunique()==3
  assert set(out['picks'].id)<=set(out['top'].id)
  subset=out['allposes'].query('pose==1 and inside==False')
  assert not set(subset.id)&set(out['picks'].id),subset
  for r in out['picks'].itertuples():
   assert r.DILI<.5 and r.CYP3A4_Veith<.5 and r.HIA_Hou>=.5 and r.hERG<.5 and r.AMES<.5
 return out
if __name__=='__main__':
 if '--build' in sys.argv:
  for k,v in calc().items():v.to_csv(F/(k+'.csv'),index=False)
 o=verify()
 print(o.get('picks',o['top']).id.tolist())
 if '--verify' in sys.argv:
  a=raw(o['picks'].id,[42],'verify')
  b=o['allposes'];b=b[b.id.isin(a.id)&(b.seed==42)]
  norm=lambda t:t.sort_values(['id','pose']).reset_index(drop=True)
  pd.testing.assert_frame_equal(norm(a),norm(b),rtol=0,atol=1e-6)
  print('independent rerun OK')

