from audit import *
from evidence import prompt
import json,sys,docx
sys.path.insert(0,str(root.parent/'pdf_lib'))
import pymupdf
R=root/'report'
def check():
 s=json.loads((R/'solar.json').read_text(encoding='utf8'))
 assert s['model']=='upstage/solar-pro4'
 assert s['input_sha256']==hashlib.sha256(prompt().encode()).hexdigest()
 assert s['body']==json.JSONDecoder().raw_decode(s['raw'][s['raw'].index('{'):])[0]
 d=docx.Document(R/'final.docx')
 assert d.styles['Normal'].font.size.pt==11
 assert len(d.inline_shapes)==5
 assert all(v in [p.text for p in d.paragraphs] for v in s['body'].values())
 pdf=pymupdf.open(R/'final.pdf')
 assert len(pdf)==5
 norm=lambda x:''.join(x.split()).replace('\u200b','')
 txt=norm(''.join(p.get_text() for p in pdf))
 assert all(norm(v) in txt for v in s['body'].values())
 rows=[tuple(c.text for c in row.cells) for tb in d.tables for row in tb.rows]
 for i in read('ranking').itertuples():
  assert (str(int(i.order)),i.id,f'{i.CNNscore:.4f}',f'{i.CNNaffinity:.3f}',str(int(i.sumRank)),f'{int(i.seed42)} / {int(i.seed137)} / {int(i.seed2026)}') in rows
 assert all(norm(x) in txt for row in rows for x in row if x.isascii() and x)
 assert (root/'skill/screening-report/SKILL.md').read_bytes()==(root/'.opencode/skills/screening-report/SKILL.md').read_bytes()
 print('OK',len(pdf),'pages',len(rows),'rows',hashlib.sha256(json.dumps(rows).encode()).hexdigest())
if __name__=='__main__':check()
