"""Post hoc sensitivity audit. Original trial and ranking files stay unchanged."""
from rank112 import *
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
from io import BytesIO
new=[109,293,491,683,881]
def flow():
 v=pd.read_csv(E/'history/study/candidates.csv')
 mask=pd.Series(True,index=v.index)
 rows=[]
 for k,ok in [('입력',True),('중복 제외',~v.overlap),('물성',v.MW.between(200,500)&v.logP.between(1,5)&(v.TPSA<=120)&(v.HBD<=5)&(v.HBA<=10)),('용해도',(v.logS>=-4.5)&(v.MLP>=-4.5)),('SR-MMP',v.MMP<.2),('전하·입체',~v.charged&(v.unspecified==0)),('HIA',v.HIA_Hou>=.5),('hERG',v.hERG<.5),('AMES',v.AMES<.5),('DILI',v.DILI<.5),('CYP3A4',v.CYP3A4_Veith<.5),('도킹',v.id.isin(read('first').id)),('반복',v.id.isin(read('repeat').id))]:
  if k=='도킹':assert set(v[mask].id)==set(read('first').id)==set(read('input').id)
  mask &= ok
  counts=v[mask].source.value_counts()
  rows.append([k,int(counts.ChEMBL),int(counts.BRICS),int(mask.sum())])
 assert set(v[mask].id)==set(read('top').id)==set(read('repeat').id)
 return pd.DataFrame(rows,columns=['stage','ChEMBL','BRICS','total'])
def chart(f):
 with plt.rc_context({'font.family':'Malgun Gothic','font.size':10,'axes.unicode_minus':False}):
  fig,axes=plt.subplots(1,2,figsize=(9,3.1),gridspec_kw={'width_ratios':[1.1,1]})
  for ax,df in zip(axes,[f.iloc[:7],f.iloc[7:]]):
   for j,(k,c) in enumerate([('ChEMBL','#185d9b'),('BRICS','#008276')]):
    bars=ax.barh(np.arange(len(df))+(.18 if j else -.18),df[k],height=.34,color=c,label=k)
    ax.bar_label(bars,padding=3,fontsize=9,color=c)
   ax.set_yticks(range(len(df)),df.stage);ax.invert_yaxis();ax.set_xlim(0,df.BRICS.max()*1.24)
   ax.xaxis.set_visible(False);ax.tick_params(length=0);ax.spines[:].set_visible(False)
  fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False)
  fig.tight_layout(rect=(0,0,1,.91));buf=BytesIO()
  fig.savefig(buf,format='png',dpi=210,bbox_inches='tight');plt.close(fig)
  return buf.getvalue()
def poses():
 atoms=[l for l in (E/'history/study/fixed.pdb').read_text().splitlines() if l.startswith('ATOM') and l[76:78].strip()!='H']
 tree=cKDTree([[float(l[i:i+8]) for i in (30,38,46)] for l in atoms])
 ids=read('picks').id.tolist()
 fresh=raw(ids,[137]+new,'quality')
 runs=read('quality')
 assert len(runs)==18 and (runs.code==0).all() and (runs.poses==3).all()
 assert set(zip(runs.id,runs.seed))==set(zip(fresh.id,fresh.seed))
 old=read('allposes')
 def norm(x):return x[x.id.isin(ids)&(x.seed==137)].sort_values(['id','pose']).reset_index(drop=True)
 pd.testing.assert_frame_equal(norm(fresh),norm(old),atol=1e-6,rtol=0)
 rows=[]
 for folder,table in [('dock',old),('quality',fresh),('extra_dock',read('extra_poses'))]:
  for (i,s),group in table.groupby(['id','seed']):
   ms=Chem.SDMolSupplier(str(F/folder/f'{i}_{s}.sdf'),removeHs=False,sanitize=False)
   for r in group.itertuples():
    m=ms[r.pose-1];idx=[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()>1]
    dist,nd=tree.query(m.GetConformer().GetPositions()[idx])
    j=dist.argmin();line=atoms[nd[j]]
    rows.append([folder,i,s,r.pose,r.energy,r.score,r.aff,r.inside,dist[j],line[17:20]+line[22:26].strip(),line[12:16].strip(),idx[j],m.GetAtomWithIdx(idx[j]).GetSymbol()])
 x=pd.DataFrame(rows,columns=['folder','id','seed','pose','energy','score','aff','inside','distance','residue','atom','ligand_idx','element'])
 x['flag']=(x.energy>=0)|(x.distance<2)|~x.inside
 return x
def sensitivity(d):
 x=d[d.folder=='dock'];ids=read('top').id.tolist()
 choices={'original':x[x.pose==1],'no42':x[(x.pose==1)&(x.seed!=42)],'negative':x[x.energy<0].drop_duplicates(['id','seed']),'geometry':x[(x.energy<0)&(x.distance>=2)&x.inside].drop_duplicates(['id','seed'])}
 rows=[]
 for key,a in choices.items():
  if key!='no42':
   g=a[a.seed==42].copy()
   g['avg']=g[['score','aff']].rank(ascending=False).mean(axis=1)
   assert set(g.sort_values(['avg','score','id'],ascending=[True,False,True]).head(12).id)==set(ids)
  b=a[a.id.isin(ids)].copy()
  assert len(b)==(48 if key=='no42' else 60)
  b['avg']=b.groupby('seed')[['score','aff']].rank(ascending=False).mean(axis=1)
  for i,v in b.groupby('id').avg.mean().items():rows.append([key,i,v,len(a)])
 y=pd.DataFrame(rows,columns=['rule','id','meanRank','runs'])
 y['order']=y.groupby('rule').meanRank.rank(method='min')
 return y
def compute():
 x=poses();a=x[(x.folder=='quality')&(x.seed!=137)&(x.pose==1)]
 z=a.groupby('id').agg(score=('score','median'),aff=('aff','median'),sd=('aff','std'),flags=('flag','sum'),min_distance=('distance','min')).reset_index()
 return dict(flow_final=flow(),qc_poses=x,scenarios=sensitivity(x),newseeds=z)
def check():
 for k,v in compute().items():pd.testing.assert_frame_equal(v,read(k),check_dtype=False,atol=1e-8,rtol=1e-8)
 from PIL import Image
 assert np.array_equal(np.asarray(Image.open(BytesIO(chart(flow())))),np.asarray(Image.open(BytesIO((F/'flow_final.png').read_bytes())))),'flow pixels'
if __name__=='__main__':
 if '--build' in sys.argv:
  for k,v in compute().items():v.to_csv(F/(k+'.csv'),index=False)
  (F/'flow_final.png').write_bytes(chart(flow()))
 check()
 print(read('newseeds'))
 print(read('scenarios').query('order<=3'))
 print(read('qc_poses').query("folder=='quality' and seed==137 and id=='CHEMBL174107'").to_string(index=False))

