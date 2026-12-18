from audit import *
import matplotlib.pyplot as plt
from rdkit.Chem import Draw
from sklearn.metrics import precision_recall_curve
plt.rcParams.update({'font.family':'Malgun Gothic','axes.unicode_minus':False,'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#cedde4','text.color':'#153650'})
blue,green,red='#225b9b','#00847d','#bf502c'
def save(name):
 plt.tight_layout()
 plt.savefig(S/(name+'.png'),dpi=235,bbox_inches='tight')
 plt.close()
verify()
a=read('ranking')
f=read('flow')
fig,ax=plt.subplots(figsize=(8,2.75))
for k,color,dy in [('ChEMBL',blue,5),('BRICS',green,-16)]:
 ax.plot(f.stage,f[k],'o-',lw=2,color=color,label=k)
 for i,v in enumerate(f[k]):
  ax.annotate(str(v),(i,v),xytext=(0,dy if f.ChEMBL[i]>=f.BRICS[i] else (-16 if k=='ChEMBL' else 5)),textcoords='offset points',ha='center',color=color)
ax.set_ylim(-730,4850);ax.legend(frameon=False);ax.set_ylabel('남은 구조 수');ax.grid(axis='y',alpha=.15)
save('flow')
fig,(x,y)=plt.subplots(1,2,figsize=(8,3.2))
t=read('../paired_test')
for k,c,l in [('MLP',green,'MLP'),('prediction',blue,'Extra Trees')]:
 x.scatter(t.actual,t[k],s=11,color=c,alpha=.65,label=l)
x.plot([-10,2],[-10,2],color='gray',ls='--');x.set(xlabel='실측 logS',ylabel='예측 logS');x.legend(frameon=False)
t=read('../MMP_test')
pr,rc,_=precision_recall_curve(t.actual,t.prediction)
y.plot(rc,pr,color=blue);y.axhline(t.actual.mean(),ls='--',color=red,label='양성 비율');y.legend(frameon=False);y.set(xlabel='재현율',ylabel='정밀도 · SR-MMP',ylim=(0,1.04))
save('tests')
fig,x=plt.subplots(figsize=(8,3.8))
b=read('poses').query("pose==1 and id!='OHT'")
for i,r in a.iterrows():
 z=b[b.id==r.id]
 color=green if r.source=='BRICS' else blue
 x.plot([z.CNNscore.min(),z.CNNscore.max()],[i,i],color=color,lw=2)
 x.scatter(z.CNNscore,[i]*3,color=color,s=25)
x.set_yticks(range(len(a)),a.id);x.invert_yaxis();x.grid(axis='x',alpha=.2);x.set_xlabel('CNNscore   /   각 점은 한 번의 도킹에서 첫 번째로 반환된 자세')
save('runs_plot')
z=a[a.DILI<.5]
pair=[a.iloc[0],z.iloc[0] if len(z) and z.id.iloc[0]!=a.id.iloc[0] else a.iloc[1]]
Draw.MolsToGridImage([Chem.MolFromSmiles(r.key) for r in pair],molsPerRow=2,subImgSize=(700,350),legends=[r.id for r in pair]).save(S/'pair.png')
fig,x=plt.subplots(figsize=(8,2.35))
for i,r in enumerate(pair):
 vals=r[['HIA_Hou','hERG','AMES','DILI','CYP3A4_Veith']].astype(float)
 bars=x.bar(np.arange(5)+.35*(i-.5),vals,width=.34,color=[blue,green][i],label=r.id)
 x.bar_label(bars,fmt='%.2f',fontsize=9)
x.set_xticks(range(5),['장 흡수','hERG 차단','AMES','간 손상','CYP3A4 억제']);x.axhline(.5,color=red,ls='--');x.set_ylim(0,1.22);x.legend(loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.5,1.22))
save('risks')
