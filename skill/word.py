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
sec.left_margin=sec.right_margin=Cm(2);sec.top_margin=Cm(1.7);sec.bottom_margin=Cm(1.55)
sec.header_distance=sec.footer_distance=Cm(.85)
s=json.loads(Path('report/solar.json').read_text(encoding='utf8'))
t=s['body'];assert t==json.JSONDecoder().raw_decode(s['raw'][s['raw'].index('{'):])[0]
d.core_properties.author='Solar Pro 4';d.core_properties.title=t['title']
blue='1C5CAB';ink='142D46';gray='475D70';teal='006D68'
for name,size,color in [('Normal',11,ink),('Title',20,ink),('Heading 1',15,blue),('Heading 2',12,teal),('Caption',9,gray)]:
 st=d.styles[name];st.font.name='Malgun Gothic';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string(color);st.font.italic=False
 st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'맑은 고딕')
 f=st.paragraph_format;f.space_before=Pt(6 if name.startswith('Heading') else 0);f.space_after=Pt(3);f.line_spacing=1.0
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
from audit import read,S
from evidence import prompt
import hashlib
assert s['input_sha256']==hashlib.sha256(prompt().encode()).hexdigest()
a=read('ranking');b=a.iloc[0];z=a[a.DILI<.5].iloc[0]
f=read('flow');m=read('../metrics');u=read('../comparison').iloc[0];e=read('../enrichment').iloc[0]
c=read('candidates');hist=read('history');r=read('redock').query('pose==1')
def plot(n):fig('study/'+n,14 if n=='pair' else 15.5 if n in ['tests','risks'] else 16.6)
def page(n,title):
 d.add_heading(str(n)+'   /   '+title,1).paragraph_format.page_break_before=True
d.add_paragraph(t['title'],'Title')
table([['선별 결과','후속 검토 대상'],['도킹 종합 1위',f'{b.id}    ·    간 손상 예측 점수 {b.DILI:.3f}'],['DILI < 0.50 추가',f'{z.id}    ·    기존 도킹 순위 {int(z.order)}위 / {len(a)}종']],[4.4,12.6])
h('1   /   질환과 결합 부위')
body('target')
table([['표적 정보','선정 근거 및 범위'],['질환 [1, 5]','ER 양성 유방암  ·  사람 ESR1 유전자 산물 ERα (P03372)'],['비교 [6]','CYP19A1  ·  에스트로겐 합성 경로'],['구조 [2]','3ERT  ·  A 사슬  ·  1.90 Å  ·  4-하이드록시타목시펜(OHT)']],[3.6,13.4])
h('두 화합물군의 단계별 선별')
body('library')
plot('flow')
cap('그림 1   각 기준을 순서대로 적용한 뒤 남은 구조 수. 중복은 ESOL 또는 SR-MMP 자료와 같은 표준 SMILES를 뜻한다. 전하·입체 단계에서 형식전하가 있거나 잠재 입체화학이 미지정된 구조를 보류했다.')
body('selection')
core=lambda v:set(c[c.source==v].core.dropna())
cap(f"비어 있지 않은 Murcko 골격   ChEMBL {len(core('ChEMBL')):,}개  ·  BRICS {len(core('BRICS')):,}개  ·  원자료에 없던 골격 {len(core('BRICS')-core('ChEMBL')):,}개   |   study/parents.csv · library.csv")
page(2,'예측 모델의 선택과 검증')
body('models')
table([['모델','입력과 역할','선별 기준'],['RDKit','분자량·지용성·극성·수소결합','아래 물성 범위'],['Extra Trees','물성 8개 → 수용해도 logS','두 모델 모두 ≥ −4.5'],['MLP (32, 16)','표준화한 같은 입력 → logS','단위 log₁₀(mol/L)'],['랜덤 포레스트','물성 + Morgan → SR-MMP','양성 점수 < 0.20'],['ADMET-AI v2 [7]','분자 그래프 → 흡수·독성 등','HIA ≥ 0.50'],['Chemprop 앙상블','같은 모델의 hERG·변이원성','hERG, AMES 각 < 0.50'],['GNINA 1.1 [4]','복합체 3D 격자 → CNN 재채점','두 지표의 순위 합']],[4.3,7.4,5.3])
cap('물성 범위   MW 200–500 Da · logP 1–5 · TPSA ≤ 120 Å² · HBD ≤ 5 · HBA ≤ 10. logS 하한은 약 32 μM이다. SR-MMP에는 보수적인 경계를, 그래프 모델에는 이진 분류 경계를 적용했다. 모두 탐색용 기준이다.')
h('같은 골격이 훈련과 시험에 함께 들어가지 않도록 분할')
plot('tests')
cap('그림 2   왼쪽은 ESOL 시험군과 일치선, 오른쪽은 Tox21 시험군의 정밀도–재현율 곡선이다. Murcko 골격 그룹의 20%를 한 번 분리했다(seed 42). 평가 후 전체 자료로 재학습했다. [3]')
table([['과제','훈련 / 시험','시험 결과'],['logS',f'{m.train[0]} / {m.test[0]}',f'MAE   트리 {u.ET_MAE:.3f} · MLP {u.MLP_MAE:.3f} · 중앙값 {m.baseline[0]:.3f}'],['SR-MMP',f'{m.train[1]} / {m.test[1]}',f'ROC-AUC {e.ROC_AUC:.3f} · AP {e.AP:.3f} · 양성률 {e.prevalence:.3f}']],[3,3.4,10.6])
body('validation')
cap(f'상위 5%의 교란 양성 {int(e.hits)}/{int(e.k)}건 · EF5% {e.EF5:.2f}배. 사전학습 모델의 학습 구조 중복과 외부 성능은 확인하지 못했다.')
page(3,'선별 기준에 따른 후보 변화')
d.add_heading('1차 선두 '+hist.id.iloc[0]+'의 용해도 재평가',2)
body('sensitivity')
q=read('sensitivity')
table([['logS 하한','MMP < 0.15','MMP < 0.20','MMP < 0.25']]+[[str(k)]+list(g['count']) for k,g in q[q['mode']=='both'].groupby('threshold')],[4,4.3,4.4,4.3])
v=q[(q.threshold==-4.5)&(q.MMP==.2)].set_index('mode')['count']
cap(f"표 1   두 용해도 모델을 모두 적용한 그래프 평가 전 잔류 수. 기준점(−4.5, 0.20)에서 트리 단독 {v.logS:,}종, MLP 단독 {v.MLP:,}종, 동시 적용 {v.both:,}종. 변경 조건의 추가 후보는 도킹하지 않았다.")
h('기존 도킹 후보의 재판정')
reasons={'solubility':'용해도','state':'입체·전하','dock':'재도킹','hERG':'hERG','AMES':'AMES'}
table([['기존 순위순','트리 logS','MLP logS','hERG','AMES','판정']]+[[i.id,*[f'{x:.3f}' for x in (i.logS,i.MLP,i.hERG,i.AMES)],reasons[i.decision]] for i in hist.itertuples()],[4.2,2.7,2.7,2.2,2.2,3])
cap(f'표 2   최초 미통과 단계 기준. 기존 물성 통과 {u.total:,.0f}종 중 {u.different:,.0f}종에서 용해도 판정이 갈렸다. 1차 결과 확인 후 두 모델의 동시 통과를 요구했다. 기존 후보도 비교용으로 그래프 예측을 수행했다.')
h('기준 리간드의 재도킹')
table([['난수 시드','중원자 RMSD (Å)','CNNscore','CNNaffinity']]+[[i.seed,f'{i.rmsd:.3f}',f'{i.CNNscore:.3f}',f'{i.CNNaffinity:.3f}'] for i in r.itertuples()],[3.4,5,4.2,4.4])
cap(f'표 3   OHT의 좌표를 다시 생성한 뒤 첫 자세와 결정 자세를 대칭 보정해 비교했다. 추가 정렬 없이 계산한 중앙값 {r.rmsd.median():.3f} Å, 사전 설정한 허용 상한 2 Å.   |   study/redock.csv')
body('control')
cap('3ERT의 물과 리간드를 제거하고 불완전한 552번 잔기를 제외했다. 306–551번 구간에서 PDBFixer로 11개 잔기의 원자를 복원하고 pH 7.4에서 수소를 추가했다. Meeko로 수용체를 변환했다.')
page(4,'세 차례 도킹에서 순위가 유지되는가')
body('stability')
plot('runs_plot')
cap('그림 3   파랑은 ChEMBL, 청록은 BRICS. 선은 세 시드의 최솟값과 최댓값을 잇는다. OHT 기준 여백 6 Å, exhaustiveness 4, CPU 2개씩 최대 4건 병렬, crossdock_default2018 단일 CNN을 사용했다.')
table([['순위','구조 ID','자세','친화도','순위 합','시드별 순위']]+[[j+1,i.id,f'{i.CNNscore:.4f}',f'{i.CNNaffinity:.3f}',int(i.sumRank),f'{int(i.seed42)} / {int(i.seed137)} / {int(i.seed2026)}'] for j,i in enumerate(a.itertuples())],[1.6,4.4,2.4,2.5,2.4,3.7])
cap('표 4   각 실행의 첫 자세에서 CNNscore(자세)와 CNNaffinity(예측 친화도)를 얻었다. 각 중앙값의 내림차순 순위를 합산해 작은 순서로 정렬했다. 동점은 자세 중앙값, ID 순으로 풀었다. 시드는 42 / 137 / 2026 순이다.')
runs=read('runs');poses=read('poses').query("id!='OHT'")
cap(f'품질 점검   후보 {len(runs)}회 중 초기 위치 경고 {(runs.initial>0).sum()}회, 탐색 중 상자 이탈 경고 {(runs.outside>0).sum()}회, 방향족 변환 경고 {(runs.aromatic>0).sum()}회. 저장한 {len(poses)}개 자세 중 OHT 좌표 범위 ±6 Å를 벗어난 자세는 {(~poses.in_bounds).sum()}개, 순위에 사용한 첫 자세 중에는 {(~poses[poses.pose==1].in_bounds).sum()}개였다.')
page(5,'결합 순위와 간 손상 위험의 비교')
body('lead')
plot('pair')
par=read('parents').set_index('id').loc[z.id]
cap(f'그림 4   왼쪽은 도킹 선두, 오른쪽은 DILI < 0.50을 추가로 만족한 구조다. {z.id}의 부모는 {par.left_parent}와 {par.right_parent}이다.   |   RDKit 2D 구조')
table([['구조 ID','MW','logP','TPSA','트리 logS','MLP logS','MMP']]+[[i.id,f'{i.MW:.1f}',f'{i.logP:.2f}',f'{i.TPSA:.1f}',f'{i.logS:.2f}',f'{i.MLP:.2f}',f'{i.MMP:.3f}'] for i in [b,z]],[4.2,1.8,1.8,1.8,2.7,2.7,2])
plot('risks')
cap('그림 5   ADMET-AI 분류 점수. 장 흡수는 높을수록, 나머지는 낮을수록 유리하다. 점선은 0.50이며 간 손상과 CYP3A4 억제는 종합 순위에 반영하지 않은 경고 지표다.   |   study/admet.csv')
body('tradeoff')
body('limits')

d.add_heading('참고 문헌과 데이터',2)
for line in ['[1] NCI, Hormone Therapy for Breast Cancer. cancer.gov/types/breast/breast-cancer-treatment/hormone-therapy','[2] Shiau et al. Cell (1998). ERα와 4-하이드록시타목시펜 복합체. doi.org/10.2210/pdb3ERT/pdb','[3] Wu et al. Chem. Sci. (2018). MoleculeNet · Lipophilicity, Delaney, Tox21. doi.org/10.1039/C7SC02664A','[4] McNutt et al. J. Cheminform. (2021). GNINA 1.0. doi.org/10.1186/s13321-021-00522-2']:cap(line)
cap('[5] UniProt P03372 · uniprot.org/uniprotkb/P03372/entry     [6] NCI · cancer.gov/about-cancer/treatment/drugs/letrozole')
cap('[7] ADMET-AI 2.0.1 · pypi.org/project/admet-ai/2.0.1/ · 본문 작성 Solar Pro 4')
assert all(any(value in p.text for p in d.paragraphs) for value in t.values()),'Solar 본문 누락'
d.save('report/final.docx')



