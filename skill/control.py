from pathlib import Path
import os, subprocess, time
import numpy as np,pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem,rdMolAlign
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
ref=Chem.MolFromPDBFile('reference.pdb',sanitize=False)
tpl=Chem.MolFromSmiles('CCC(=C(c1ccc(O)cc1)c1ccc(OCCN(C)C)cc1)c1ccccc1')
ref=AllChem.AssignBondOrdersFromTemplate(tpl,ref)
Chem.AssignStereochemistryFrom3D(ref)
print(Chem.MolToSmiles(ref),flush=True)
xyz=ref.GetConformer().GetPositions()
print((xyz.min(0)+xyz.max(0))/2,flush=True)
Chem.MolToMolFile(ref,'OHT_ref.sdf')
q=Chem.AddHs(Chem.MolFromSmiles(Chem.MolToSmiles(ref)))
assert AllChem.EmbedMolecule(q,randomSeed=42)==0
AllChem.UFFOptimizeMolecule(q)
Chem.MolToMolFile(q,'OHT.sdf')
if not Path('OHT_poses.sdf').exists():
 start=time.monotonic()
 with open('OHT.log','w') as out:
  subprocess.run(['wsl','-d','Ubuntu','--','/tmp/gninaER','-r','protein.pdb','--autobox_ligand','reference.pdb','--autobox_add','5','--cpu','2','--no_gpu','--exhaustiveness','3','--num_modes','3','--seed','42','--cnn_scoring','rescore','--cnn','crossdock_default2018','-l','OHT.sdf','-o','OHT_poses.sdf'],stdout=out,stderr=subprocess.STDOUT,check=True)
 Path('control_seconds.txt').write_text(str(round(time.monotonic()-start,2)))
rows=[]
for j,m in enumerate(Chem.SDMolSupplier('OHT_poses.sdf')):
 m=Chem.RemoveHs(m)
 assert m.GetNumAtoms()==ref.GetNumAtoms()
 rows.append([j+1,rdMolAlign.CalcRMS(m,ref),m.GetDoubleProp('CNNscore'),m.GetDoubleProp('CNNaffinity'),m.GetDoubleProp('minimizedAffinity')])
df=pd.DataFrame(rows,columns=['pose','RMSD_A','CNNscore','CNNaffinity','Vina'])
print(df)
df.to_csv('control.csv',index=False)
