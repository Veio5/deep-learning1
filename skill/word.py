from pathlib import Path
import os,json
os.chdir(Path(__file__).resolve().parents[1])
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import pandas as pd
def csv(n):return pd.read_csv('experiment/history/'+n+'.csv')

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
def cap(x):d.add_paragraph(x,'Caption').paragraph_format.space_after=Pt(1.5)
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
from facts112 import read,prompt,E
import hashlib
assert s['input_sha256']==hashlib.sha256(prompt().encode()).hexdigest()
a=read('ranking');p=read('picks');b=p.iloc[0];g=read('generation');f=csv('study/flow')
v=csv('study/candidates');v=v[v.decision.isin(['dock','same_core','budget'])]
r=csv('study/redock').query('pose==1');m=csv('metrics');u=csv('comparison').iloc[0];e=csv('enrichment').iloc[0]
runs=pd.concat([read('first'),read('repeat')])
def page(n,title):d.add_heading(str(n)+'   /   '+title,1).paragraph_format.page_break_before=True
def plot(n,w=16.5):fig('final/'+n,w)
d.add_paragraph(t['title'],'Title')
body('decision')
table([['검토 순서','구조 ID','출처','평균 순위','간 손상','CYP3A4']]+[[['주후보','예비 1','예비 2'][j],i.id,i.source,f'{i.meanRank:.2f}',f'{i.DILI:.3f}',f'{i.CYP3A4_Veith:.3f}'] for j,i in enumerate(p.itertuples())],[2.6,4.3,2.6,2.6,2.4,2.5])
cap('표 1   12종 재평가군에서 두 도킹 지표의 시드별 순위를 평균했다. 값이 작을수록 우선이다. 마지막 두 열은 간 손상과 대사효소 억제 분류 점수다. 임상적 안전성은 확인되지 않았다.')
h('1   /   표적과 탐색 범위')
body('target')
cap('ER 양성 유방암 [1] · 사람 ESR1 / P03372 [5] · 3ERT A 사슬 1.90 Å [2] · 기준 리간드 4-하이드록시타목시펜(OHT) · 비교 표적 CYP19A1 [6]')
body('library')
plot('flow_final',16.6)
cap('그림 1   ChEMBL과 BRICS 각 4,200종의 선별 경로. 왼쪽에서 오른쪽으로 이어지며 두 패널의 축 범위가 다르다. 중복은 ESOL 또는 SR-MMP 자료와 동일한 표준 SMILES다. 전하·입체 단계에서 형식전하와 미지정 입체구조를 걸렀다.')
body('selection')
x=read('input')
table([['공통 통과','DILI < 0.50','CYP3A4 < 0.50','1차 도킹','반복 평가'],[len(v),sum(v.DILI<.5),len(x),len(read('first')),len(a)]],[3.8,3.1,3.9,2.9,3.3])
cap(f"이전 선두 {csv('study/history').id.iloc[0]}은 초기 용해도 재평가 대상이다. 직전 도킹 선두 {csv('study/ranking').id.iloc[0]}의 DILI는 {csv('study/ranking').DILI.iloc[0]:.3f}였다. 후속 도킹군은 ChEMBL {(x.source=='ChEMBL').sum()}종과 BRICS {(x.source=='BRICS').sum()}종이다.")
page(2,'예측 모델과 골격 분리 시험')
body('models')
times=read('timing').set_index('model').seconds;gt=read('graph_time').iloc[0]
table([['모델','입력 및 역할','판정 기준','시간(초)'],['Extra Trees','8개 물성의 트리 앙상블','logS ≥ −4.5',f'{times.logS:.2f}'],['MLP (32, 16)','표준화 물성의 비선형 결합','logS ≥ −4.5',f'{times.MLP:.2f}'],['랜덤 포레스트','물성 + Morgan → SR-MMP','< 0.20',f'{times.MMP:.2f}'],['ADMET-AI [7]','원자·결합 간 메시지 전달','아래 5항목',f'{gt.seconds:.2f}'],['GNINA 1.1 [4]','3D 격자의 공간 패턴 학습','순위 평균',f'{runs.seconds.mean():.2f}']],[4.1,7.3,3.3,2.3])
cap(f'표 2   CPU 환경의 경과 시간. 앞 세 행은 추가 생성물 {int(read("timing").predicted.iloc[0])}종에 대한 모델 재학습과 예측, 그래프는 {int(gt.n)}종 모델 로딩과 추론, 도킹은 실행 1회 평균이다. 입력 수와 작업 범위가 다르다.')
cap('MW 200–500 Da · logP 1–5 · TPSA ≤ 120 Å² · HBD ≤ 5 · HBA ≤ 10. 두 logS 모델 동시 통과. HIA ≥ 0.50, hERG·AMES·DILI·CYP3A4 억제 각 < 0.50. 사전학습 데이터 중복은 확인하지 못했다.')
fig('history/study/tests',13.5)
cap('그림 2   ESOL 실측·예측값과 Tox21 정밀도–재현율. Murcko 골격 그룹 20%를 시험용으로 한 번 분리했다(seed 42). 평가 이후 전체 자료로 재학습했다. [3]')
table([['과제','훈련 / 시험','시험 성능'],['logS',f'{m.train[0]} / {m.test[0]}',f'MAE   트리 {u.ET_MAE:.3f} · MLP {u.MLP_MAE:.3f} · 중앙값 {m.baseline[0]:.3f}'],['SR-MMP',f'{m.train[1]} / {m.test[1]}',f'ROC-AUC {e.ROC_AUC:.3f} · AP {e.AP:.3f} · 양성률 {e.prevalence:.3f}']],[3,3.4,10.6])
body('validation')
table([['MMP 상한','통과 음성','탈락 음성','통과 양성','탈락 양성']]+[[f'{i.cut:.2f}',i.TN,i.FP,i.FN,i.TP] for i in read('cutoffs').itertuples()],[3.4]*5)
body('threshold')
page(3,'도킹 대조 실험과 순위 안정성')
body('control')
cap('수용체에서 물과 리간드를 제거하고 306–551번 구간의 불완전한 11개 잔기를 PDBFixer로 복원했다. pH 7.4 수소 추가 후 Meeko로 변환했다. OHT 기준 여백 6 Å, CPU 2개, exhaustiveness 4, crossdock_default2018을 사용했다.')
table([['OHT 재도킹','시드 42','시드 137','시드 2026','중앙값'],['RMSD (Å)',*[f'{i:.3f}' for i in r.rmsd],f'{r.rmsd.median():.3f}']],[4,3,3,3.6,3.4])
cap('표 3   기준 결정 자세와 첫 자세의 대칭 보정 중원자 RMSD. 추가 정렬을 하지 않았으며 허용 상한은 중앙값 2 Å이다.')
plot('stability',14.7)
cap('그림 3   왼쪽은 시드 42의 첫 자세, 오른쪽은 상위 12종의 다섯 시드 결과다. 붉은 선은 선정한 세 구조, 마름모는 평균이다. 시드 42는 두 단계에 함께 쓰였다. CNNscore와 CNNaffinity는 같은 모델의 출력이다.')
table([['구조 ID','자세','친화도','평균 순위','중앙값법','DILI 가중']]+[[i.id,f'{i.score:.3f}',f'{i.aff:.3f}',f'{i.meanRank:.2f}',int(i.medianRank),int(i.riskRank)] for i in a.head(3).itertuples()],[4.4,2,2.2,2.8,2.8,2.8])
cap('표 4   평균 순위 상위 3종. 자세와 친화도는 각 중앙값이다. 마지막 두 열은 지표별 중앙값 순위 평균 및 도킹 순위 평균 80%와 DILI 오름차순 순위 20%를 합친 대안의 등수다. 최종 선발은 골격당 1종으로 제한했다.')
body('stability')
sc=read('scenarios').pivot(index='id',columns='rule',values='meanRank')
table([['평균 순위','기존 기준','42 제외','음수 에너지','품질 필터']]+[[i,*[f'{sc.loc[i,k]:.3f}' for k in ['original','no42','negative','geometry']]] for i in p.id[:2]],[4.4,3.1,2.8,3.7,3])
cap('첫 시드(42) 제외는 같은 12종에서 계산했다. 음수 에너지 조건은 각 실행에서 처음으로 0 kcal/mol 미만인 자세를 썼다. 품질 필터는 여기에 최소 중원자 거리 ≥ 2 Å와 상자 내 위치를 요구했다. 둘 다 사후 분석이다.')
body('anomaly')
q=read('allposes')
cap(f'후보 도킹 {len(runs)}회 · 초기 위치 경고 {(runs.initial>0).sum()}회 · 탐색 중 이탈 경고 {(runs.outside>0).sum()}회 · 방향족 변환 경고 {(runs.aromatic>0).sum()}회. OHT 좌표 범위 ±6 Å 밖의 저장 자세 {(~q.inside).sum()}/{len(q)}개, 첫 자세 {(~q[q.pose==1].inside).sum()}/{len(runs)}개. 최종 세 구조의 첫 자세는 모두 범위 안에 있었다.')
page(4,'후보 구조와 결합 부위의 근접 잔기')
body('structure')
plot('structures',14.6)
cap('그림 4   왼쪽부터 주후보, 예비 1, 예비 2의 RDKit 구조. ID와 분자식은 아래 표에 같은 순서로 표시했다.')
groups=read('groups').set_index('id')
table([['ID','분자식','MW','logP','TPSA','HBD/A']]+[[i.id,groups.loc[i.id,'formula'],f'{i.MW:.1f}',f'{i.logP:.2f}',f'{i.TPSA:.1f}',f'{int(i.HBD)} / {int(i.HBA)}'] for i in p.itertuples()],[4.3,4.1,2.1,2,2.2,2.3])
plot('pocket',13.5)
cap('그림 5   주후보의 시드별 평균 순위 중 중앙값에 해당하는 첫 자세를 주성분 평면에 투영했다. 회색은 가까운 네 잔기, 점선은 최소 중원자 거리(3D)다. 오른쪽은 다섯 실행의 접촉 빈도다. 거리만으로 수소결합을 판정하지 않았다.')
plot('risk',12.4)
cap('그림 6   장 흡수(HIA)는 높을수록, 나머지 경고 점수는 낮을수록 유리하다. 점선은 탐색용 분류 경계다.')
qc=read('qc_poses')
ab=qc[(qc.folder=='quality')&(qc.seed==137)&(qc.id==p.id[1])].sort_values('pose')
h('시드 137 재실행   /   '+p.id[1])
table([['자세','에너지¹','최소 거리','최근접 잔기','CNNscore']]+[[i.pose,f'{i.energy:+.2f}',f'{i.distance:.3f} Å',i.residue,f'{i.score:.4f}'] for i in ab.itertuples()],[1.9,3.2,3.5,4.3,4.1])
cap(f'¹ GNINA 최소화 에너지(kcal/mol). 첫 자세의 탄소 간 거리 {ab.distance.iloc[0]:.3f} Å는 입체 충돌 가능성을 시사한다.')
page(5,'REINVENT4 추가 탐색과 해석 한계')
body('generation')
table([['PubChem 모델','생성','고유 구조','새 골격','1차 통과','ADMET']]+[[['미세조정 전','미세조정 후'][j],i.total,i.unique,i.cores,i.local,i.graph] for j,i in enumerate(g.itertuples())],[4.2,2,2.9,2.4,2.8,2.7])
cap('표 5   본선 112종의 SMILES를 3 epoch 학습하고 같은 시드로 생성했다. 기존 8,400종에 없는 유효 고유 구조와 비어 있지 않은 새 Murcko 골격을 각각 집계했다. [8]')
ep=read('extra_poses').query('pose==1').merge(read('extra_join')[['id','arm','DILI']])
ep['rank']=ep[['score','aff']].rank(ascending=False).mean(axis=1)
table([['별도 도킹','ID','자세','친화도','DILI']]+[[{'prior':'조정 전','tuned':'조정 후'}[i.arm],i.id,f'{i.score:.3f}',f'{i.aff:.3f}',f'{i.DILI:.3f}'] for i in ep.sort_values(['rank','score'],ascending=[True,False]).head(3).itertuples()],[4,3.5,3.2,3.2,3.1])
cap(f'표 6   추가 통과군 {len(ep)}종을 시드 42로 한 번씩 도킹했다. 두 점수의 내림차순 순위 평균 상위 3종이다. 본선과 반복 횟수가 달라 본선 순위에서 분리했다. 선별에 쓴 자료로 미세조정했으므로 독립 검증으로 볼 수 없다.')
cap(f'미세조정 전후 생성물과 학습군 112종 사이의 Morgan 최대 유사도 평균은 {g.sim[0]:.3f}에서 {g.sim[1]:.3f}로 변했다. RNN은 SMILES의 다음 토큰을 예측하며, 단일 생성 시드의 결과다.')
h('최종 세 구조의 추가 도킹')
fresh=read('newseeds').set_index('id')
table([['구조 ID','자세 중앙값','친화도 중앙값','친화도 표준편차']]+[[i,*[f'{fresh.loc[i,k]:.3f}' for k in ['score','aff','sd']]] for i in p.id],[4.4,3.8,4.1,4.7])
cap(f'새 시드 109, 293, 491, 683, 881의 첫 자세에서 품질 필터 미통과 {int(fresh["flags"].sum())}/15건. 세 후보만 추가 평가했으며 사전 규칙으로 정한 12종 순위는 유지했다.')

body('limits')


d.add_heading('참고 문헌',2).paragraph_format.space_before=Pt(2)
for line in ['[1] NCI, Hormone Therapy for Breast Cancer · cancer.gov (Breast Cancer Treatment)','[2] Shiau et al. Cell (1998). ERα와 4-하이드록시타목시펜 복합체. doi.org/10.2210/pdb3ERT/pdb','[3] Wu et al. Chem. Sci. (2018). MoleculeNet · Lipophilicity, Delaney, Tox21. doi.org/10.1039/C7SC02664A','[4] McNutt et al. J. Cheminform. (2021). GNINA 1.0. doi.org/10.1186/s13321-021-00522-2']:cap(line)
cap('[5] UniProt P03372 · uniprot.org/uniprotkb/P03372/entry     [6] NCI · cancer.gov/about-cancer/treatment/drugs/letrozole')
cap('[7] ADMET-AI 2.0.1 · pypi.org/project/admet-ai/2.0.1/ · 본문 작성 Solar Pro 4')
cap('[8] REINVENT4 · github.com/MolecularAI/REINVENT4 · PubChem prior · doi.org/10.5281/zenodo.20701824')
assert all(any(value in p.text for p in d.paragraphs) for value in t.values()),'Solar 본문 누락'
if __name__=='__main__':d.save('report/final.docx')



