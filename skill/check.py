from facts112 import *
import sys,docx,hashlib
sys.path.insert(0,str(root.parent/'pdf_lib'))
import pymupdf
R=root/'report'
def check():
 s=json.loads((R/'solar.json').read_text(encoding='utf8'))
 assert s['model']=='upstage/solar-pro4'
 assert s['input_sha256']==hashlib.sha256(prompt().encode()).hexdigest()
 assert s['body']==json.JSONDecoder().raw_decode(s['raw'][s['raw'].index('{'):])[0]
 import re
 numeric=lambda k:set(re.findall(r'(?<![A-Za-z0-9])\d+(?:\.\d+)?',s['body'][k]))
 assert {str(int(i)) for i in tests().iloc[1][['FN','FP']]}<=numeric('threshold')
 assert {str(int(i)) for i in read('generation')[['cores','graph']].values.flatten()}<=numeric('generation')
 assert '동점' in s['body']['anomaly'] and read('scenarios').query("rule=='geometry' and order==1").id.item() in s['body']['anomaly']
 assert all(i in s['body']['decision'] for i in read('picks').id)
 d=docx.Document(R/'final.docx')
 assert d.styles['Normal'].font.size.pt==11
 assert len(d.inline_shapes)==6
 assert all(v in [p.text for p in d.paragraphs] for v in s['body'].values())
 pdf=pymupdf.open(R/'final.pdf')
 assert len(pdf)==5,len(pdf)
 norm=lambda x:''.join(x.split()).replace('\u200b','')
 txt=norm(''.join(p.get_text() for p in pdf))
 assert all(norm(v) in txt for v in s['body'].values())
 rows=[tuple(c.text for c in row.cells) for tb in d.tables for row in tb.rows]
 for j,i in enumerate(read('picks').itertuples()):
  assert (['주후보','예비 1','예비 2'][j],i.id,i.source,f'{i.meanRank:.2f}',f'{i.DILI:.3f}',f'{i.CYP3A4_Veith:.3f}') in rows
 for i in read('ranking').head(3).itertuples():
  assert (i.id,f'{i.score:.3f}',f'{i.aff:.3f}',f'{i.meanRank:.2f}',str(int(i.medianRank)),str(int(i.riskRank))) in rows
 for i in read('cutoffs').itertuples():
  assert (f'{i.cut:.2f}',str(i.TN),str(i.FP),str(i.FN),str(i.TP)) in rows
 for j,i in enumerate(read('generation').itertuples()):
  assert (['미세조정 전','미세조정 후'][j],str(i.total),str(i.unique),str(i.cores),str(i.local),str(i.graph)) in rows
 import word
 expected=[tuple(c.text for c in row.cells) for tb in word.d.tables for row in tb.rows]
 assert rows==expected,'Word table mismatch'
 images=lambda doc:[doc.part.related_parts[z._inline.graphic.graphicData.pic.blipFill.blip.embed].blob for z in doc.inline_shapes]
 assert images(d)==images(word.d)
 assert images(d)[0]==(F/'flow_final.png').read_bytes()
 assert [p.text for p in d.paragraphs]==[p.text for p in word.d.paragraphs]
 for row in rows:
  for x in row:assert norm(x) in txt,x
 assert (root/'skill/screening-report/SKILL.md').read_bytes()==(root/'.opencode/skills/screening-report/SKILL.md').read_bytes()
 print('OK',len(pdf),'pages',len(rows),'rows',hashlib.sha256(json.dumps(rows).encode()).hexdigest())
if __name__=='__main__':check()
