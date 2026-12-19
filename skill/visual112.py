from rank112 import *
from rdkit.Chem import Draw
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Malgun Gothic','axes.unicode_minus':False,'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#cedde4','text.color':'#153650'})
blue,green,red='#225b9b','#00847d','#bf502c'
def save(n):
 plt.tight_layout()
 plt.savefig(F/(n+'.png'),dpi=235,bbox_inches='tight')
 plt.close()
o=verify()
a=o['screen'];b=o['ranking'];p=o['picks']
fig,(ax,ay)=plt.subplots(1,2,figsize=(8,3.3),gridspec_kw={'width_ratios':[1,1.25]})
for k,c in [('ChEMBL',blue),('BRICS',green)]:
 d=a[a.source==k]
 ax.scatter(d.score,d.aff,color=c,s=16,label=k,alpha=.72)
d=a.head(12)
ax.scatter(d.score,d.aff,s=65,edgecolors=red,facecolors='none',label='재평가')
ax.legend(frameon=False,fontsize=8);ax.set(xlabel='CNNscore',ylabel='CNNaffinity')
for j,i in enumerate(b.id):
 z=o['per_seed'].query('id==@i')['rank']
 color=red if i in list(p.id) else blue
 ay.plot([z.min(),z.max()],[j,j],color=color,lw=1.5)
 ay.scatter(z,[j]*5,s=12,color=color)
 ay.scatter(z.mean(),j,marker='D',facecolors='white',edgecolors=color,s=32,zorder=5)
ay.set_yticks(range(len(b)),b.id,fontsize=8);ay.invert_yaxis();ay.set_xlabel('시드별 두 순위 평균   /   ◇ 전체 평균')
ay.grid(axis='x',alpha=.2)
save('stability')
Draw.MolsToGridImage([Chem.MolFromSmiles(k) for k in p.key],molsPerRow=3,subImgSize=(580,360),legends=p.id.tolist()).save(F/'structures.png')
fig,(ax,ay)=plt.subplots(1,2,figsize=(8,3.45),gridspec_kw={'width_ratios':[1.35,1]})
lead=p.id[0]
u=o['per_seed'].query('id==@lead').copy()
u['delta']=(u['rank']-u['rank'].median()).abs()
seed=u.sort_values(['delta','seed']).iloc[0].seed
m=next(iter(Chem.SDMolSupplier(str(F/'dock'/f'{lead}_{seed}.sdf'),removeHs=False,sanitize=False)))
xyz=m.GetConformer().GetPositions()
atoms=[l for l in (E/'history/study/fixed.pdb').read_text().splitlines() if l.startswith('ATOM') and l[76:78].strip()!='H']
protein=np.array([[float(l[i:i+8]) for i in (30,38,46)] for l in atoms])
names=np.array([l[17:20]+l[22:26].strip() for l in atoms])
c=read('contacts').query('id==@lead')
near=c[c.seed==seed].nsmallest(4,'distance')
# orthogonal projection to ligand principal plane
heavy=xyz[[a.GetIdx() for a in m.GetAtoms() if a.GetAtomicNum()>1]]
origin=heavy.mean(0);v=np.linalg.svd(heavy-origin,full_matrices=False)[2][:2].T
x=(xyz-origin)@v;y=(protein-origin)@v
for name in near.residue:
 idx=np.where(names==name)[0]
 for i in idx:
  for j in idx:
   if i<j and np.linalg.norm(protein[i]-protein[j])<1.95:ax.plot(*y[[i,j]].T,color='#adc3d3',lw=1.7,zorder=0)
for bond in m.GetBonds():
 i,j=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
 if min(m.GetAtomWithIdx(k).GetAtomicNum() for k in (i,j))>1:ax.plot(*x[[i,j]].T,color='#163f54',lw=2)
for atom in m.GetAtoms():
 if atom.GetAtomicNum()>1:ax.scatter(*x[atom.GetIdx()],s=38,color={'N':blue,'O':red,'S':'#ebac23','F':green,'Cl':green}.get(atom.GetSymbol(),'#163f54'),zorder=4)
for j,r in enumerate(near.itertuples()):
 point=y[r.proteinIndex]
 ax.plot(*np.array([point,x[r.ligandIndex]]).T,'--',color=green,lw=1.4)
 ax.annotate(r.residue+' '+format(r.distance,'.2f')+' Å',xy=point,xycoords='data',xytext=(.02 if j%2==0 else .98,.99 if j<2 else .01),textcoords='axes fraction',ha='left' if j%2==0 else 'right',va='top' if j<2 else 'bottom',fontsize=8,color=green,arrowprops=dict(arrowstyle='-',color=green,lw=.7),bbox=dict(fc='white',ec='none',pad=1))
ax.set_aspect('equal',adjustable='datalim');ax.margins(.25);ax.axis('off');ax.set_title(f'{lead}   /   seed {seed}',fontsize=10)
freq=c.groupby('residue').seed.nunique().sort_values(ascending=False).head(9).sort_values()
ay.barh(freq.index,freq,color=green,height=.59);ay.set_xlim(0,5.2);ay.set_xticks(range(6));ay.set_xlabel('4 Å 이내에 나타난 시드 수');ay.grid(axis='x',alpha=.2)
save('pocket')
fig,ax=plt.subplots(figsize=(8,2.45))
labels=['HIA','hERG','AMES','DILI','CYP3A4']
for j,r in enumerate(p.itertuples()):
 bars=ax.bar(np.arange(5)+.25*(j-1),[r.HIA_Hou,r.hERG,r.AMES,r.DILI,r.CYP3A4_Veith],width=.23,color=[blue,green,red][j],label=r.id)
 ax.bar_label(bars,fmt='%.2f',fontsize=8)
ax.set_xticks(range(5),labels);ax.axhline(.5,color='#697c88',ls='--',lw=1);ax.set_ylim(0,1.22);ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,1.25))
save('risk')
