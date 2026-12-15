from pathlib import Path
import os,json
os.chdir(Path(__file__).resolve().parents[1])
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import pandas as pd
def csv(n):return pd.read_csv('experiment/'+n+'.csv')
from audit import verify
verified=verify()
d=Document();sec=d.sections[0]
sec.page_height=Cm(29.7);sec.page_width=Cm(21)
sec.left_margin=sec.right_margin=Cm(2);sec.top_margin=Cm(1.7);sec.bottom_margin=Cm(1.65)
sec.header_distance=sec.footer_distance=Cm(.85)
s=json.loads(Path('report/solar.json').read_text(encoding='utf8'))
t=s['body'];assert t==json.JSONDecoder().raw_decode(s['raw'][s['raw'].index('{'):])[0]
d.core_properties.author='Solar Pro 4';d.core_properties.title=t['title']
blue='1C5CAB';ink='142D46';gray='475D70';teal='006D68'
for name,size,color in [('Normal',11,ink),('Title',20,ink),('Heading 1',15,blue),('Heading 2',12,teal),('Caption',9,gray)]:
 st=d.styles[name];st.font.name='Malgun Gothic';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string(color);st.font.italic=False
 st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'맑은 고딕')
 f=st.paragraph_format;f.space_before=Pt(6 if name.startswith('Heading') else 0);f.space_after=Pt(4);f.line_spacing=1.08
def label(p,x,c=blue,size=9):
 r=p.add_run(x);r.bold=True;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(c)
label(sec.header.paragraphs[0],'DEEP LEARNING     /     ONCOLOGY                                         ERα     •     VIRTUAL SCREENING')
foot=sec.footer.paragraphs[0];foot.alignment=2;label(foot,'ER 양성 유방암     /     3ERT                                      ',gray)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
def h(x):d.add_heading(x,1)
def body(k):
 keys=[k]+sorted([x for x in t if x.startswith(k) and x[len(k):].isdigit()],key=lambda x:int(x[len(k):]))
 d.add_paragraph(' '.join(t[x] for x in keys))
def cap(x):d.add_paragraph(x,'Caption')
def fig(n,w=16.6):
 p=d.add_paragraph();p.alignment=1;p.paragraph_format.space_after=Pt(1)
 p.add_run().add_picture('experiment/'+n+'.png',width=Cm(w))
def table(rows,widths):
 tb=d.add_table(rows=0,cols=len(widths));tb.autofit=False
 for col,w in zip(tb.columns,widths):col.width=Cm(w)
 for i,row in enumerate(rows):
  cells=tb.add_row().cells
  for j,(c,x) in enumerate(zip(cells,row)):
   c.width=Cm(widths[j]);p=c.paragraphs[0];p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=1.0
   r=p.add_run(str(x));r.bold=(not i or j==0);r.font.size=Pt(11);r.font.color.rgb=RGBColor.from_string('FFFFFF' if not i else ink)
   sh=OxmlElement('w:shd');sh.set(qn('w:fill'),blue if not i else ('E8F2F9' if i%2 else 'F5F8FB'));c._tc.get_or_add_tcPr().append(sh)
a=csv('ranking');m=csv('metrics');cnt=csv('counts')
d.add_paragraph(t['title'],'Title')
table([['선별 요약','결과'],['연구 범위','ChEMBL 4,200종  →  물성·독성 통과 796종  →  ERα 도킹 8종'],['종합 1위',a.id[0]+'   |   자세 1위 · 친화도 2위 · 순위 합 3']],[3.5,13.5])
h('1. 질병과 표적 선정')
body('target')
table([['항목','연구 설정','출처'],['질환','에스트로겐 수용체 양성 유방암','[1]'],['선정','사람 에스트로겐 수용체 알파(ERα) · ESR1 · 직접 결합','[2, 5]'],['비교','아로마타제 · CYP19A1 · 에스트로겐 생성 억제','[6]'],['기준 구조','PDB 3ERT의 A 사슬 · 4-하이드록시타목시펜(OHT)','[2]']],[3.2,12,1.8])
cap('표 1. 질환과 결합 부위 선정 근거. 참고 문헌은 5쪽에 수록했다.')
h('2. 후보 선별 과정')
body('library')
fig('flow',15.2)
cap('그림 1. 단계별 잔여 화합물 수. 막전위는 미토콘드리아 막전위 감소 시험을 뜻한다.  |  counts.csv')
body('filter')
d.add_heading('2.1 대표 후보의 선별 기록',2)
table([['ID','Ro5 위반','logP','logS','막전위','골격 대표'],[a.id[0],'0개','3.218','-3.965','0.113','유사도 1위']],[4,2.6,2,2,2.5,3.9])
cap('Ro5는 Lipinski의 약물 유사성 규칙이다. logP는 계산값이고 logS와 막전위 점수는 예측값이다.  |  audit.csv')
d.add_page_break()
h('3. 물성과 독성 예측으로 후보 좁히기')
criteria=['MoleculeNet Lipophilicity 수록 화합물','학습 자료와 최대 조각의 정규 SMILES가 일치','MW 200~500 Da, logP 1~5, TPSA ≤ 120 Å², HBD ≤ 5, HBA ≤ 10','예측 logS ≥ -4.5 (용해도 단위 mol/L)','SR-MMP 양성 예측 점수 < 0.20','Murcko 골격별 OHT 유사도 최고 1종','OHT 유사도 순 상위 8종']
table([['단계','남은 수','제외 수','적용 기준']]+[[r.step,f'{r.left:,}',f'{r.removed:,}',criteria[i]] for i,r in cnt.iterrows()],[2.7,2,2,10.3])
cap('표 2. 첫 제외 사유 기준 집계. HBD와 HBA는 각각 수소 결합 주개와 받개 수다.  |  audit.csv')
body('models')
fig('filters',13.3)
cap('그림 2. 각 단계 진입 시점의 예측 분포. 붉은 점선은 선별 기준이다.  |  audit.csv')
d.add_heading('3.1 골격을 분리한 모델 평가',2)
table([['모델','학습 / 평가','평가 지표','결과','비교 기준'],['용해도 · Extra Trees','1,002 / 115','MAE','0.649','중앙값 1.499'],['용해도 · MLP','1,002 / 115','MAE','0.826','중앙값 1.499'],['막전위 · RF','3,989 / 1,742','ROC AUC','0.863','무작위 0.500']],[4.7,3.5,3,2,3.8])
cap('표 3. 회귀는 평균절대오차(MAE)가 낮을수록, 분류는 ROC AUC가 높을수록 우수하다. 트리 160개, MLP 은닉층 32·16. 물성 통과 2,844종 중 용해도 판정 불일치 617종.  |  metrics.csv · comparison.csv')
body('validation')
d.add_page_break()
from section import control_page
control_page(h,body,cap,fig,table,csv,d)
h('5. ERα 결합 부위의 도킹 결과')
body('selection')
fig('scores',15.1)
cap('그림 4. 세 포즈의 점수 범위와 첫 포즈(진한 점). 주황색은 종합 1위다.  |  poses.csv')
table([['ChEMBL ID','유사도','logS','MMP','자세','친화도','순위 합']]+[[r.id]+[f'{v:.3f}' for v in (r.sim,r.logS,r.MMP,r.CNNscore,r.CNNaffinity)]+[f'{r.sumRank:g}'] for r in a.itertuples()],[3.9,2.2,2.1,2.1,2.1,2.3,2.3])
cap('표 7. OHT와의 Morgan 지문 Tanimoto 유사도, GNINA CNNscore(자세, 0~1)와 CNNaffinity(예측 pK). 두 점수 모두 높을수록 우선한다. 순위 합이 같으면 자세 점수가 높은 순이다.  |  ranking.csv')
body('tradeoff')
d.add_heading('5.1 선별 기준을 바꿨을 때',2)
body('sensitivity')
cap('계산 조건   GNINA 1.1 · crossdock_default2018 · CPU · exhaustiveness 3 · seed 42 · OHT 기준 자동 상자에 5 Å 추가  |  dock.py · threshold.csv')
d.add_page_break()
h('6. 대표 구조와 검증 과제')
fig('structures',13.2)
cap('그림 5. 도킹한 8종의 2차원 구조. 청록색으로 Murcko 골격을 표시했다.  |  ranking.csv · RDKit')
body('lead');body('limits')
d.add_heading('참고 문헌과 데이터',2)
for line in ['[1] 미국 국립암연구소(NCI), Hormone Therapy for Breast Cancer. cancer.gov/types/breast/breast-cancer-treatment/hormone-therapy','[2] Shiau et al. Cell (1998). ERα와 4-하이드록시타목시펜 복합체. doi.org/10.2210/pdb3ERT/pdb','[3] Wu et al. Chem. Sci. (2018). MoleculeNet · Lipophilicity, Delaney, Tox21. doi.org/10.1039/C7SC02664A','[4] McNutt et al. J. Cheminform. (2021). GNINA 1.0. doi.org/10.1186/s13321-021-00522-2']:cap(line)
cap('[5] UniProt P03372 · uniprot.org/uniprotkb/P03372/entry     [6] NCI · cancer.gov/about-cancer/treatment/drugs/letrozole')
cap('분석 환경   RDKit 2026.09.3 · scikit-learn 1.10.0 · GNINA 1.1 · 본문 작성 Solar Pro 4')
assert all(any(value in p.text for p in d.paragraphs) for value in t.values()),'Solar 본문 누락'
d.save('report/final.docx')



