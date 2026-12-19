from pathlib import Path
import os,numpy as np,pandas as pd
from rdkit import Chem
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
plt.rcParams.update({'font.family':'Malgun Gothic','font.size':12,'axes.unicode_minus':False})
ref=Chem.MolFromMolFile('OHT_ref.sdf')
xyz=ref.GetConformer().GetPositions()
ctr=(xyz.min(axis=0)+xyz.max(axis=0))/2
pd.DataFrame([ctr],columns=['x_A','y_A','z_A']).to_csv('pocket.csv',index=False)
fig,axes=plt.subplots(1,3,figsize=(10,3.1),layout='constrained')
v=pd.read_csv('control.csv')
for i,(ax,m) in enumerate(zip(axes,Chem.SDMolSupplier('OHT_poses.sdf'))):
 for mol,c,w in [(ref,'#899bac',3.8),(m,'#006f71',2)]:
  pts=mol.GetConformer().GetPositions()
  for b in mol.GetBonds():
   z=pts[[b.GetBeginAtomIdx(),b.GetEndAtomIdx()]]
   ax.plot(z[:,0],z[:,2],lw=w,color=c,alpha=.87,solid_capstyle='round')
 ax.set_xlim(19,41);ax.set_ylim(14,34);ax.set_aspect('equal');ax.axis('off')
 ax.set_title(f'포즈 {i+1}     {v.RMSD_A[i]:.2f} Å',color='#143b65',weight='bold')
fig.savefig('overlay.png',dpi=210)
