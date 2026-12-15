from pathlib import Path
import os,hashlib
import pandas as pd,numpy as np
from sklearn.metrics import roc_auc_score,mean_absolute_error
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def require(cond,file):
 if not cond:raise ValueError('검산 실패 / 생성 중단: '+file)
def csv(k):return pd.read_csv('experiment/'+k+'.csv',keep_default_na=False)
def verify():
 a=csv('audit'); c=csv('counts'); r=csv('ranking'); p=csv('poses'); runs=csv('runs')
 require(len(a)==a.id.nunique()==len(csv('Lipophilicity'))==4200,'audit.csv / Lipophilicity.csv')
 src=csv('Lipophilicity').set_index('CMPD_CHEMBLID')
 require((src.loc[a.id,'smiles'].values==a.smiles.values).all(),'audit.csv smiles')
 g=a[a.status!='overlap']
 ns=[len(a),len(g)]
 g=g[g.MW.between(200,500)&g.logP.between(1,5)&(g.TPSA<=120)&(g.HBD<=5)&(g.HBA<=10)]
 ns.append(len(g))
 require(set(g.id)==set(a.loc[~a.status.isin(['overlap','properties']),'id']),'audit.csv properties')
 g=g[g.logS>=-4.5];ns.append(len(g))
 g=g[g.MMP<.20];ns.append(len(g))
 reps=g.sort_values(['sim','id'],ascending=[False,True]).drop_duplicates('core')
 ns.extend([len(reps),len(reps.head(8))])
 require(ns==c.left.tolist() and c.removed.tolist()==[0]+list(-np.diff(ns)),'counts.csv')
 require(set(reps.id)==set(a[a.representative].id) and len(reps)==567,'audit.csv representative')
 ids=set(reps.id[:8])
 require(ids==set(a[a.status=='dock'].id)==set(r.id)==set(p.id)==set(runs.id) and len(runs)==len(r)==8,'runs.csv / ranking.csv')
 require(runs.result.eq('success').all() and len(p)==24 and not p.duplicated(['id','pose']).any(),'poses.csv / runs.csv')
 for id in ids:
  for suf in ['.log','.sdf','_poses.sdf']:
   path=Path('experiment')/(id+suf);require(path.stat().st_size>0,str(path))
 require(np.allclose(r[['CNNscore','CNNaffinity','Vina']],p[p.pose==1].set_index('id').loc[r.id,['CNNscore','CNNaffinity','Vina']],atol=.00001),'ranking.csv / poses.csv')
 require(np.allclose(r[['logS','MMP','sim']],a.set_index('id').loc[r.id,['logS','MMP','sim']],atol=.00001),'ranking.csv / audit.csv')
 require(r[['CNNscore','CNNaffinity']].rank(ascending=False).sum(axis=1).eq(r.sumRank).all() and r.sort_values(['sumRank','CNNscore'],ascending=[True,False]).id.tolist()==r.id.tolist(),'ranking.csv order')
 m=csv('metrics');t=csv('paired_test');b=csv('MMP_test')
 require(np.allclose([mean_absolute_error(t.actual,t.prediction),mean_absolute_error(t.actual,t.MLP),roc_auc_score(b.actual,b.prediction)],[m.score[0],csv('comparison').MLP_MAE[0],m.score[1]]),'metrics.csv')
 require(csv('control').pose.tolist()==[1,2,3] and np.isfinite(csv('control').RMSD_A).all(),'control.csv')
 for k in ['flow','filters','scores','structures','overlay']:
  require(Path('experiment/'+k+'.png').stat().st_size>0,k)
 for f in ['skill/screening-report/SKILL.md','.opencode/skills/screening-report/SKILL.md']:
  require(Path(f).read_bytes()==Path('skill/screening-report/SKILL.md').read_bytes(),f)
 for line in Path('experiment/SHA256SUMS').read_text().splitlines():
  h,f=line.split('  ');require(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f)
 return dict(counts=ns,representatives=len(reps),first_three=reps.id[:3].tolist(),top_three=r.id[:3].tolist(),poses=len(p),failures=int((runs.result!='success').sum()))
if __name__=='__main__':print(verify())
