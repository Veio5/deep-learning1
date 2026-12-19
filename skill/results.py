from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rdkit import Chem
from rdkit.Chem import Draw
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.metrics import roc_curve
plt.rcParams.update({'font.family':'Malgun Gothic','axes.unicode_minus':False,'font.size':12,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#abbaca','axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':12})
blue='#1c5cab';teal='#008477';red='#bd4d24'
a=pd.read_csv('audit.csv')
n=len(a);counts=[['ChEMBL',n,0]]
for k,l in zip(['overlap','properties','solubility','toxicity','same_core','keep'],['중복 제외','물성','용해도','막전위','골격 대표','도킹']):
 x=sum(a.status==k);n-=x;counts.append([l,n,x])
pd.DataFrame(counts,columns=['step','left','removed']).to_csv('counts.csv',index=False)
assert len(a)==4200 and n==8
fig,ax=plt.subplots(figsize=(9.4,2.75),layout='constrained')
ax.bar(range(7),[v for _,v,_ in counts],color=[blue]*4+[teal]*3,width=.68)
for i,(_,v,_) in enumerate(counts):ax.text(i,v+85,f'{v:,}',ha='center',weight='bold')
ax.set_xticks(range(7),[k for k,_,_ in counts]);ax.set_ylim(0,4900);ax.set_yticks([]);ax.spines['left'].set_visible(False)
fig.savefig('flow.png',dpi=210)
fig,(x,y)=plt.subplots(1,2,figsize=(9.4,3.4),layout='constrained')
g=a[~a.status.isin(['overlap','properties'])]
x.hist(g.logS,bins=36,color=blue);x.axvline(-4.5,ls='--',color=red)
x.set(xlabel='예측 logS (mol/L의 상용로그)',ylabel='화합물 수',title='A   용해도 기준 적용 전')
y.hist(g[g.logS>=-4.5].MMP,bins=32,color=teal);y.axvline(.2,ls='--',color=red)
y.set(xlabel='SR-MMP 양성 예측 점수',ylabel='화합물 수',title='B   용해도 통과 후')
fig.savefig('filters.png',dpi=210)
sens=[]
for s in [-5,-4.5,-4]:
 for m in [.15,.2,.25]:
  f=g[(g.logS>=s)&(g.MMP<m)]
  sens.append([s,m,len(f),f.core.fillna('').nunique()])
pd.DataFrame(sens,columns=['logS','MMP','n','cores']).to_csv('threshold.csv',index=False)
p=a[a.status=='dock'].copy()
rows=[]
for id in p.id:
 for j,mol in enumerate(Chem.SDMolSupplier(id+'_poses.sdf',sanitize=False)):
  rows.append([id,j+1]+[float(mol.GetProp(k)) for k in ('CNNscore','CNNaffinity','minimizedAffinity')])
poses=pd.DataFrame(rows,columns=['id','pose','CNNscore','CNNaffinity','Vina'])
assert len(poses)==24
poses.to_csv('poses.csv',index=False)
p=p.merge(poses[poses.pose==1],on='id')
p['sumRank']=p[['CNNscore','CNNaffinity']].rank(ascending=False).sum(axis=1)
p=p.sort_values(['sumRank','CNNscore'],ascending=[True,False]).reset_index(drop=True)
p.round(5).to_csv('ranking.csv',index=False)
print(p[['id','CNNscore','CNNaffinity','Vina','sumRank','key']].to_string())
fig,axs=plt.subplots(1,2,figsize=(9.4,3.4),sharey=True,layout='constrained')
for ax,col in zip(axs,['CNNscore','CNNaffinity']):
 for i,r in p.iterrows():
  vs=poses.loc[poses.id==r.id,col]
  ax.hlines(i,min(vs),max(vs),lw=2,color='#aec1d5')
  ax.scatter(vs,[i]*3,c='#aec1d5',s=26)
  ax.scatter(r[col],i,c=red if i==0 else blue,s=60)
 ax.set_yticks(range(8),p.id);ax.grid(axis='x',alpha=.2);ax.set_title(col)
axs[0].invert_yaxis()
fig.savefig('scores.png',dpi=210)
fig,axs=plt.subplots(4,2,figsize=(9.4,8.4),layout='constrained')
for i,r in p.iterrows():
 m=Chem.MolFromSmiles(r.key)
 idx=m.GetSubstructMatch(MurckoScaffold.GetScaffoldForMol(m))
 ax=axs.flat[i]
 ax.imshow(Draw.MolToImage(m,size=(880,320),highlightAtoms=list(idx),highlightColor=(.65,.9,.86)))
 ax.axis('off');ax.set_title(f'{i+1}    {r.id}',pad=0,fontsize=14,color=blue)
fig.savefig('structures.png',dpi=210)
