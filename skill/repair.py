"""Repair only incomplete side chains in the observed continuous segment."""
from pathlib import Path
import os,sys,subprocess,random
from io import StringIO
os.environ['OPENMM_CPU_THREADS']='2'
from pdbfixer import PDBFixer
from openmm.app import PDBFile
from openmm import Platform
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
random.seed(42)
Path('study').mkdir(exist_ok=True)
pdb=''.join(l for l in Path('protein.pdb').read_text().splitlines(True) if l.startswith('ATOM') and int(l[22:26])<552)+'END\n'
fix=PDBFixer(pdbfile=StringIO(pdb))
fix.platform=Platform.getPlatformByName('Reference')
fix.missingResidues={}
fix.findMissingAtoms()
Path('study/repair.txt').write_text(''.join(f'{r.name} {r.id} '+','.join(z.name for z in atoms)+'\n' for r,atoms in fix.missingAtoms.items()))
fix.addMissingAtoms(seed=42)
fix.addMissingHydrogens(7.4)
with open('study/fixed.pdb','w') as fh:PDBFile.writeFile(fix.topology,fix.positions,fh,keepIds=True)
subprocess.run([sys.executable,'-m','meeko.cli.mk_prepare_receptor','--read_pdb','study/fixed.pdb','-o','study/receptor','-p'],check=True)
assert Path('study/receptor.pdbqt').stat().st_size>0
