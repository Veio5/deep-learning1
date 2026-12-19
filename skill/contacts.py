from rank112 import *
from rdkit.Chem import rdMolDescriptors
def generate():
 picks=read('picks')
 atoms=[l for l in (E/'history/study/fixed.pdb').read_text().splitlines() if l.startswith('ATOM') and l[76:78].strip()!='H']
 xyz=np.array([[float(l[i:i+8]) for i in (30,38,46)] for l in atoms])
 names=np.array([l[17:20]+l[22:26].strip() for l in atoms])
 pairs=[];groups=[]
 for r in picks.itertuples():
  m=Chem.MolFromSmiles(r.key)
  patterns={'cyclic imide':'[C;R](=O)[N;R][C;R](=O)','geminal difluoride':'C(F)F','thioether':'[#6]S[#6]','benzene':'c1ccccc1','aromatic N':'n','amide':'C(=O)N','sulfonamide':'S(=O)(=O)N','alcohol/phenol':'[OH]','ester':'C(=O)O[#6]','ether':'[#6;!$(C=O)]O[#6;!$(C=O)]','fluorine':'F','chlorine':'Cl','nitrile':'C#N','ketone':'[#6]C(=O)[#6]','aliphatic amine':'[NX3;!$(N-C=O);!$(N-S)]','sulfone':'[#6]S(=O)(=O)[#6]'}
  groups.append([r.id,rdMolDescriptors.CalcMolFormula(m),rdMolDescriptors.CalcNumAromaticRings(m),' / '.join(n for n,s in patterns.items() if m.HasSubstructMatch(Chem.MolFromSmarts(s)))])
  for s in seeds:
   mol=next(iter(Chem.SDMolSupplier(str(F/'dock'/f'{r.id}_{s}.sdf'),sanitize=False,removeHs=False)))
   ii=np.array([z.GetIdx() for z in mol.GetAtoms() if z.GetAtomicNum()>1])
   lig=mol.GetConformer().GetPositions()[ii]
   dist=np.linalg.norm(xyz[:,None,:]-lig[None,:,:],axis=2)
   for name in np.unique(names[dist.min(1)<=4]):
    indices=np.where(names==name)[0]
    i,j=np.unravel_index(dist[indices].argmin(),dist[indices].shape);i=indices[i]
    pairs.append([r.id,s,name,atoms[i][12:16].strip(),i,ii[j],dist[i,j]])
 df=pd.DataFrame(pairs,columns=['id','seed','residue','atom','proteinIndex','ligandIndex','distance'])
 return df,pd.DataFrame(groups,columns=['id','formula','aromaticRings','groups'])
if __name__=='__main__':
 for name,d in zip(['contacts','groups'],generate()):d.to_csv(F/(name+'.csv'),index=False)
 print(d)
