from pathlib import Path
import os,csv,subprocess,concurrent.futures
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
def run(id):
 args=['wsl','-d','Ubuntu','--','/tmp/gninaER','-r','protein.pdb','--autobox_ligand','reference.pdb','--autobox_add','5','--cpu','2','--no_gpu','--exhaustiveness','3','--num_modes','3','--seed','42','--cnn_scoring','rescore','--cnn','crossdock_default2018','-l',id+'.sdf','-o',id+'_poses.sdf']
 with open(id+'.log','w') as log: subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,check=True)
 print(id,flush=True)
ids=[r['id'] for r in csv.DictReader(open('audit.csv')) if r['status']=='dock']
with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(run,ids))
