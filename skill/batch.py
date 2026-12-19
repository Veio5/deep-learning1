from descriptors import *
import subprocess,sys,time,concurrent.futures
os.chdir('..')
folder=Path('final/dock');folder.mkdir(exist_ok=True,parents=True)
p=pd.read_csv('history/study/candidates.csv')
p=p[p.decision.isin(['dock','budget','same_core'])&(p.DILI<.5)&(p.CYP3A4_Veith<.5)].sort_values('id')
assert len(p)==p.key.nunique()==112
print(p.source.value_counts(),flush=True)
phase=sys.argv[1]
if phase=='first':
 p.iloc[:,:p.columns.get_loc('decision')+1].to_csv('final/input.csv',index=False)
 seeds=[42]
elif phase=='repeat':
 p=pd.read_csv('final/top.csv')
 seeds=[137,2026,777,314]
elif phase=='extra':
 p=pd.read_csv('final/extra_join.csv').query('pass_all==True')
 seeds=[42]
 folder=Path('final/extra_dock');folder.mkdir(exist_ok=True)
elif phase=='quality':
 p=pd.read_csv('final/picks.csv')
 seeds=[137,109,293,491,683,881];folder=Path('final/quality');folder.mkdir(exist_ok=True)
elif phase=='verify':
 p=pd.read_csv('final/picks.csv')
 seeds=[42];folder=Path('final/verify');folder.mkdir(exist_ok=True)
else:raise ValueError(phase)
for r in p.itertuples():
 m=Chem.AddHs(parse(r.key))
 assert AllChem.EmbedMolecule(m,randomSeed=42)==0,r.id
 code=AllChem.UFFOptimizeMolecule(m,maxIters=1000)
 if code:print('UFF',r.id,code)
 m.SetProp('_Name',r.id)
 Chem.MolToMolFile(m,str(folder/(r.id+'.sdf')))
gnina=subprocess.check_output(['wsl','-d','Ubuntu','--','bash','-lc','echo ~/er-tools/gnina']).decode().strip()
def run(job):
 name,seed=job
 base=folder/f'{name}_{seed}'
 output=base.with_suffix('.sdf')
 args=['wsl','-d','Ubuntu','--',gnina,'-r','history/study/receptor.pdbqt','--autobox_ligand','history/reference.pdb','--autobox_add','6','--cpu','2','--no_gpu','--exhaustiveness','4','--num_modes','3','--seed',str(seed),'--cnn_scoring','rescore','--cnn','crossdock_default2018','-l',(folder/(name+'.sdf')).as_posix(),'-o',output.as_posix()]
 start=time.monotonic()
 with base.with_suffix('.log').open('w') as log:
  proc=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
 text=base.with_suffix('.log').read_text(errors='replace')
 n=output.read_text().count('$$$$') if output.exists() else 0
 print(name,seed,proc.returncode,n,flush=True)
 return [name,seed,proc.returncode,n,round(time.monotonic()-start,2),text.count('Failed to kekulize'),text.count('initial pose not within box'),text.count('ligand outside box')]
with concurrent.futures.ThreadPoolExecutor(4) as ex:
 runs=list(ex.map(run,[(i,s) for s in seeds for i in p.id]))
pd.DataFrame(runs,columns=['id','seed','code','poses','seconds','aromatic','initial','outside']).to_csv('final/'+('extra_runs' if phase=='extra' else phase)+'.csv',index=False)




