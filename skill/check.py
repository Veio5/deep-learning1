from pathlib import Path
import os,sys,json,docx,pandas as pd
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root.parent/'pdf_lib'))
import pymupdf
d=docx.Document('report/final.docx')
assert d.styles['Normal'].font.size.pt==11
s=json.loads(Path('report/solar.json').read_text(encoding='utf8'))
assert all(any(v in p.text for p in d.paragraphs) for v in s['body'].values())
r=pd.read_csv('experiment/ranking.csv')
assert len(r)==r.core.nunique()==8
assert (r[['CNNscore','CNNaffinity']].rank(ascending=False).sum(axis=1)==r.sumRank).all()
assert len(pd.read_csv('experiment/poses.csv'))==24
doc=pymupdf.open('report/final.pdf')
for i,p in enumerate(doc):
 print(i+1,p.get_text()[:90],p.get_text()[-65:])
 p.get_pixmap(matrix=pymupdf.Matrix(.72,.72)).save(str(root.parent/f'w13_{i}.png'))
print('pages',len(doc))

