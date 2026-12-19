# ERα 표적 유방암 가상 선별

[Word](report/final.docx) · [PDF](report/final.pdf) · [최종 3종](experiment/final/picks.csv) · [112종 전체 판정](experiment/final/master.csv) · [집필 스킬](skill/screening-report/SKILL.md) · [재현 기록](report/replay.json)

**주후보 BR00709 · 예비 1 CHEMBL174107 · 예비 2 BR03723**  
세 구조 모두 계산상 후속 실험 대상으로 선정했다. 결합 예측만으로 ERα 억제, 항암 활성 또는 안전성을 입증할 수 없다.

## 2026-12-19 재계산과 민감도 분석

- [최종 흐름도](experiment/final/flow_final.png)와 [단계별 집계](experiment/final/flow_final.csv)는 후보별 판정과 실행 ID를 대조한다. GNINA 112종(ChEMBL 19, BRICS 93), 반복 12종(각 1, 11)이다. history/study/flow.png는 직전 분석의 기록이다.
- [시드 137 재실행](experiment/final/quality/CHEMBL174107_137.log)에서 CHEMBL174107의 첫 자세 에너지는 +23.0132 kcal/mol로 재현됐다. 리간드 9번 원자(0부터 시작, 탄소)와 LEU536 CD2 사이 거리는 1.975 Å였다. 양의 값과 짧은 접촉은 추가 검토 근거다. 에너지는 GNINA minimizedAffinity이며 실측 결합 자유에너지와 구분한다.
- [자세별 진단](experiment/final/qc_poses.csv)은 본선 480개, 추가 생성물 81개, 재실행 및 새 시드 54개의 첫 자세와 나머지 자세를 모두 포함한다. 본선 첫 자세 160개 중 5개가 양의 에너지이고 2개가 상자 밖이다. 조건 중복을 제외하면 6개가 경고 대상이다. 이들 중 재평가군에 속하는 사례는 CHEMBL174107 시드 137 한 건이다.
- [시나리오](experiment/final/scenarios.csv)는 모든 본선 실행에 동일한 사후 규칙을 적용한다. negative는 에너지가 음수인 첫 자세, geometry는 이에 더해 최소 중원자 거리 2 Å 이상 및 OHT 직육면체 범위 안에 있는 첫 자세다. 2 Å는 이 분석의 경고 기준이다. 두 방식 모두 112종에서 다시 뽑은 상위 12종 구성은 동일하다. CHEMBL174107의 시드 137에서는 두 번째 자세가 선택된다. 점수와 순위는 반올림 전에 계산한다.
- 원래 5개 시드 평균 순위는 BR00709 2.10, CHEMBL174107 2.50이다. 첫 선별 시드를 뺀 no42에서는 둘 다 2.375이다. 동점 해소 전 값을 보존했으며 이전 ranking.csv의 drop42는 동점 해소 후 등수다. 품질 필터에서는 각각 2.20과 1.50으로 역전된다. 기존 후보 선정은 유지하되 두 물질을 모두 실험 검증 대상으로 해석한다.
- [추가 5개 시드](experiment/final/newseeds.csv)는 최종 세 구조의 반복성 점검에만 쓴다. 15개 첫 자세 모두 경고 조건에 해당하지 않았다. 이전 재실행과 별개로 이번에 3종 × 6개 시드(137 포함) 총 18회를 실행했다.

## 교수자용 파일 안내

| 질문 | 확인할 자료 |
|---|---|
| 어떤 순서로 선발했는가 | [후속 실험 계획](skill/final_plan.md), [선별 코드](skill/rank112.py) |
| 112종을 전부 계산했는가 | [입력](experiment/final/input.csv), [실행 상태](experiment/final/first.csv), [SDF와 로그](experiment/final/dock) |
| 첫 도킹과 반복 도킹에서 무엇이 달라졌는가 | [첫 순위](experiment/final/screen.csv), [개별 시드](experiment/final/per_seed.csv), [민감도](experiment/final/ranking.csv) |
| 실제 원자 좌표로 확인할 수 있는가 | [480개 자세](experiment/final/allposes.csv), [접촉 거리](experiment/final/contacts.csv), [구조 특징](experiment/final/groups.csv) |
| 생성 모델이 추가한 구조는 무엇인가 | [원본 생성 기록](experiment/final/generated.csv), [전후 비교](experiment/final/generation.csv), [ADMET](experiment/final/extra_join.csv), [추가 도킹](experiment/final/extra_dock) |
| 스킬로 작성했는가 | [지침](skill/screening-report/SKILL.md), [입력 구성](skill/facts112.py), [응답 원문](report/solar.json), [조판](skill/word.py) |

**최종 판정은 experiment/final에만 있다.** experiment/history는 최초 스크리닝과 원자료, 그 아래 study는 기존 BRICS 및 ADMET 예측과 대조 실험이다. history 안의 순위는 이전 분석 기록이다. study/candidates.csv에서 decision이 dock, budget, same_core인 562종이 기존 그래프 필터를 모두 통과했다. 기존의 도킹 여부와 무관하게 DILI < 0.50 적용 후 114종, CYP3A4_Veith < 0.50 적용 후 112종을 모두 다시 도킹했다. input.csv의 decision은 과거 상태다. 최종 master.csv의 priority가 비어 있으면 최종 3종에 들지 않은 구조다.

- CPU에서 GNINA 1.1, 복합체 3D CNN crossdock_default2018, exhaustiveness 4, 2스레드, 반환 자세 3개. 수용체는 3ERT A 사슬, OHT 기준 여백 6 Å. 첫 자세의 CNNscore와 CNNaffinity가 높을수록 우선한다. 두 값은 같은 신경망의 출력이다. energy는 최소화 점수로, 순위에는 사용하지 않았다.
- 모든 시드의 값은 동일한 시작 구조에서 탐색 난수만 바꾼 결과다. 112종에서 첫 시드로 12종을 뽑았으므로 112종 전체에 대한 5회 반복으로 해석할 수 없다. ranking.csv의 meanRank는 12종 내 각 시드 두 지표 순위의 전체 평균이다. drop 열은 해당 시드를 뺐을 때의 등수, medianRank는 중앙값 기준 등수, riskRank는 DILI 순위를 20% 반영한 등수다. 순위 동점은 자세 중앙값과 ID 순이다.
- 도킹 중 initial 경고와 탐색 단계의 outside 경고는 저장된 자세의 좌표 검사와 구분했다. inside는 OHT 중원자 좌표 범위 ±6 Å 이내에 리간드의 모든 중원자가 있는지 나타낸다. SDF의 2D 헤더 경고가 있어도 XYZ를 재생성하지 않는다. 그림의 거리는 fixed.pdb 중원자 좌표 기준이다. 결합각이나 동역학은 평가하지 않았다.
- 용해도는 두 모델이 모두 logS ≥ −4.5일 때 통과한다. 물성 8종은 MW, logP, TPSA, HBD, HBA, 회전 결합 수, 고리 수, sp3 탄소 비율이다. 랜덤 포레스트는 반경 2, 1,024비트 Morgan 지문을 더한다. MMP는 직접 학습한 SR-MMP 양성 점수다. ADMET-AI가 제공하는 별도 SR-MMP와 구분한다. HIA는 장 흡수, hERG·AMES·DILI·CYP3A4_Veith는 각각 채널 차단, 변이원성, 간 손상, 대사효소 억제에 관한 분류 출력이다.
- 3개 epoch의 REINVENT4 미세조정은 112종 SMILES 우도를 높이는 전이학습이다. 강화학습은 사용하지 않았다. 전후 각각 동일 시드로 256개씩 추출했다. generated.csv에서 new는 기존 8,400종과 비교한 조건 내 고유 구조이며 전 세계 신규 물질이라는 의미는 없다. 탈락 사유는 extra.csv, 학습 손실은 loss.csv에 있다. ADMET 통과 27종의 seed 42 결과는 별도 실험이다. 학습에 쓴 선별 기준을 다시 적용했으므로 외부 검증이 아니다.

## 1. 제출본 검증

Windows PowerShell, Python 3.15, 맑은 고딕 기준이다. 새 복제본에서 실행한다. Python 최적화 옵션은 사용하지 않는다. 오류가 나면 해당 단계를 확인한다.

~~~powershell
$env:PYTHONUTF8='1'
python -m pip install -r skill/requirements.txt
python skill/integrity.py
python skill/check.py
python skill/rank112.py --verify
~~~

해시 검사는 원본 파일에만 사용한다. check.py는 이전 선별과 보관한 도킹 SDF를 읽어 순위를 검산하고 Solar 본문, 표, 페이지 수를 대조한다. --verify는 저장된 별도 재실행 3건의 첫 시드 점수와 9개 자세를 비교한다.

## 2. 보고서 재생성

저장된 Solar 원문을 다시 조판하려면 아래에서 solar.py만 생략한다. 새 집필에는 OpenCode와 Upstage Solar Pro 4 사용 권한이 필요하며 비용이 발생할 수 있다. opencode auth login으로 로컬 인증한다. 키를 파일에 넣지 않는다. 생성 문장은 달라질 수 있다. 검토 후 수정이 필요하면 skill/screening-report/SKILL.md와 .opencode의 같은 파일을 동기화하고 재생성한다. Word 본문을 직접 수정하지 않는다.

~~~powershell
python skill/quality.py --build
python skill/visual112.py
python skill/solar.py
python skill/word.py
powershell -ExecutionPolicy Bypass -File skill/render.ps1
python skill/check.py
~~~

본문과 제목은 Solar 응답에서 가져오며 표, 그림, 방법 주석, 소제목과 참고문헌은 Python 조판 양식이다. 한 번의 새 집필에서 필수 항목이나 후보 ID 검증에 실패하면 최대 네 번까지 호출한다. Word 데스크톱은 PDF 변환에 필요하다. 그림 1 검증은 맑은 고딕과 지정한 Matplotlib 렌더링 환경에서 픽셀을 비교한다. 다른 OS 또는 폰트에서는 차이가 생길 수 있다. 검증 코드는 의미상의 모든 오류를 판별하지 못하므로 원문도 함께 검토한다.

## 3. 실제 재계산

위 검증을 마친 별도 사본을 사용한다. WSL Ubuntu의 ~/er-tools/gnina에 실행 가능한 [GNINA v1.1](https://github.com/gnina/gnina/releases/download/v1.1/gnina)을 둔다. SHA256은 cd5f12d88f63bef2f637ef183beb24f1620ba97944d88173b76fbd373e46d84f 이다. 고정 수용체 history/study/receptor.pdbqt를 이용한다. 환경과 CPU에 따라 소요 시간과 점수가 달라질 수 있다.

~~~powershell
python skill/batch.py first
python skill/rank112.py --first --build
python skill/batch.py repeat
python skill/rank112.py --build
python skill/contacts.py
python skill/batch.py verify
python skill/rank112.py --verify
python skill/batch.py quality
~~~

REINVENT4는 CLI 전체 대신 공식 Python 모델 클래스를 가져와 사용한다. 소스와 가중치는 저장소 외부에 둔다. 생성 모델과 그래프 모델은 별도 Python 3.12 환경에서 실행한다.

~~~powershell
uv venv --python 3.12 ../er-graph
uv pip install --python ../er-graph/Scripts/python.exe -r skill/graph-requirements.txt
git clone https://github.com/MolecularAI/REINVENT4.git ../REINVENT4
git -C ../REINVENT4 checkout 98816bf051eb76689692769ff432c7a07dc2aed7
curl.exe -fL https://zenodo.org/api/records/20701824/files/reinvent_pubchem.prior/content -o ../er_pubchem.prior
../er-graph/Scripts/python.exe skill/generate.py ../REINVENT4 ../er_pubchem.prior
python skill/extra112.py
../er-graph/Scripts/python.exe skill/extra_graph.py
python skill/facts112.py
python skill/batch.py extra
python skill/facts112.py
~~~

이후 2번 절차를 수행한다. 모델 파일의 MD5는 generate.py에서 검사한다. 원자료부터 이전 선별을 반복하는 절차는 [과거 분석 설명](skill/history.md)을 참고한다. GNINA 및 REINVENT4의 바이너리와 가중치는 재배포하지 않는다.

자료 출처는 [ChEMBL](https://www.ebi.ac.uk/chembl/), [MoleculeNet](https://moleculenet.org/datasets-1), [3ERT](https://www.rcsb.org/structure/3ERT), [GNINA](https://doi.org/10.1186/s13321-021-00522-2), [ADMET-AI](https://pypi.org/project/admet-ai/2.0.1/), [REINVENT4](https://github.com/MolecularAI/REINVENT4), [Zenodo 가중치](https://zenodo.org/records/20701824) 및 보고서 참고문헌에 정리했다.

