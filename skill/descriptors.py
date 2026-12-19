from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1]/'experiment/history')
import numpy as np,pandas as pd
from rdkit import Chem,RDLogger,DataStructs
from rdkit.Chem import Descriptors as D,rdFingerprintGenerator,AllChem
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier,ExtraTreesRegressor
from sklearn.metrics import mean_absolute_error,roc_auc_score,average_precision_score
RDLogger.DisableLog('rdApp.*')
gen=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=1024)
def parse(s):
 m=Chem.MolFromSmiles(s)
 if m:return max(Chem.GetMolFrags(m,asMols=True),key=lambda x:x.GetNumHeavyAtoms())
def features(m):
 return [D.MolWt(m),D.MolLogP(m),D.TPSA(m),D.NumHDonors(m),D.NumHAcceptors(m),D.NumRotatableBonds(m),D.RingCount(m),D.FractionCSP3(m)]
def clean(d):
 d=d.copy()
 d['m']=d.smiles.map(parse)
 d=d.dropna(subset=['m']).copy()
 d['key']=d.m.map(Chem.MolToSmiles)
 d['core']=d.m.map(lambda m:MurckoScaffoldSmiles(mol=m))
 return d
