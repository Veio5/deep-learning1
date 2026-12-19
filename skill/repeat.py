"""Run OHT first, then independent CPU jobs. One log per seed."""
from pathlib import Path
import os,sys,subprocess,time,concurrent.futures
import pandas as pd
from rdkit import Chem
from rdkit.Chem import rdMolAlign
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
folder=Path('study/dock');folder.mkdir(exist_ok=True)
gnina=subprocess.check_output(['wsl','-d','Ubuntu','--','bash','-lc','echo ~/er-tools/gnina']).decode().strip()
control='--control' in sys.argv
seeds=[42,137,2026]
def run(job):
 name,seed=job
 base=folder/f'{name}_{seed}'
 output=base.with_suffix('.sdf')
 ligand='OHT.sdf' if name=='OHT' else str(folder/f'{name}.sdf').replace(chr(92),'/')
 args=['wsl','-d','Ubuntu','--',gnina,'-r','study/receptor.pdbqt','--autobox_ligand','reference.pdb','--autobox_add','6','--cpu','2','--no_gpu','--exhaustiveness','4','--num_modes','3','--seed',str(seed),'--cnn_scoring','rescore','--cnn','crossdock_default2018','-l',ligand,'-o',output.as_posix()]
 start=time.monotonic()
 with base.with_suffix('.log').open('w') as log:
  proc=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
 text=base.with_suffix('.log').read_text(errors='replace')
 n=output.read_text().count('$$$$') if output.exists() else 0
 print(name,seed,proc.returncode,n,flush=True)
 return [name,seed,proc.returncode,n,round(time.monotonic()-start,2),text.count('Failed to kekulize'),text.count('initial pose not within box'),text.count('ligand outside box')]
ids=['OHT'] if control else pd.read_csv('study/selected.csv').id.tolist()
if not control:assert pd.read_csv('study/redock.csv').query('pose==1').rmsd.median()<=2
with concurrent.futures.ThreadPoolExecutor(4) as ex:
 runs=list(ex.map(run,[(i,s) for s in seeds for i in ids]))
df=pd.DataFrame(runs,columns=['id','seed','returncode','poses','seconds','aromatic','initial','outside'])
df.to_csv('study/'+('control_runs' if control else 'runs')+'.csv',index=False)
if control:
 ref=Chem.MolFromMolFile('OHT_ref.sdf')
 rows=[]
 for seed in seeds:
  for j,m in enumerate(Chem.SDMolSupplier(str(folder/f'OHT_{seed}.sdf'))):
   rows.append([seed,j+1,rdMolAlign.CalcRMS(m,ref),m.GetDoubleProp('CNNscore'),m.GetDoubleProp('CNNaffinity')])
 d=pd.DataFrame(rows,columns=['seed','pose','rmsd','CNNscore','CNNaffinity'])
 d.to_csv('study/redock.csv',index=False)
 print(d)
