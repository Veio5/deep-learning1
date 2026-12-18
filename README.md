# ERα 표적 유방암 후보물질의 가상 선별

[Word](report/final.docx) · [PDF](report/final.pdf) · [전체 판정표](experiment/study/candidates.csv) · [도킹 순위](experiment/study/ranking.csv) · [집필 스킬](skill/screening-report/SKILL.md) · [재현 기록](report/replay.json)

ChEMBL ID를 가진 MoleculeNet Lipophilicity 4,200종과 RDKit BRICS 조합 4,200종을 비교했다. **CHEMBL1682808**은 도킹 종합 1위지만 DILI 점수가 높다. 도킹군에서 DILI < 0.5까지 만족한 **BR03922**는 도킹 최하위다. 두 결과 모두 실험 우선순위에 대한 가설이다. 질병 치료 효과나 안전성, 합성 가능성, 신규성에 대한 증거는 없다.

## 채점용 경로

- **최종 계산은 experiment/study**에 있다. parents.csv에 두 부모와 절단 조각, library.csv에 물성 및 지역 모델 예측, admet.csv에 41개 그래프 예측, decisions.csv에 최초 탈락 사유, selected.csv에 도킹 입력, dock에 원본 로그와 SDF가 있다. candidates.csv는 ID와 정규 SMILES로 결합한 전체 표다. 빈 값은 미계산이다. 순위는 반올림 전 SDF 속성에서 산출한다.
- experiment 바로 아래 파일은 최초 실험과 공통 원자료다. 이 위치의 ranking.csv 등 8종 결과는 이전 실험이다. study/history.csv에서 재판정을 확인할 수 있다. experiment/SHA256SUMS는 과거 기록이고 **루트 SHA256SUMS**가 이번 제출본의 기준이다.
- [계산 전 정한 수정 규칙](skill/plan.md)은 최초 실험을 확인한 뒤 작성했다. ESOL 및 SR-MMP 중복 제거는 최대 조각의 입체 포함 canonical SMILES 기준이다. 동일 골격과 유사체가 전부 제거되지는 않는다. 골격 분할의 훈련·시험 ID는 experiment/*_split.csv, 예측은 paired_test.csv 및 MMP_test.csv에 있다. test 분할 한 번의 결과로 일반화에 한계가 있다.
- 물성 8개는 MW, logP, TPSA, HBD, HBA, 회전 결합 수, 고리 수, sp3 탄소 비율이다. Morgan은 반경 2, 1024비트다. SR-MMP와 hERG, AMES, DILI, CYP3A4_Veith는 높으면 경고, HIA_Hou는 높을수록 흡수에 유리하다. HIA는 생체이용률과 구분한다. ADMET-AI 자체의 SR-MMP 열과 직접 학습한 MMP는 별개다. CYP3A4는 억제 예측이다. 모델 해시는 study/model_hashes.txt에 있다.
- OHT 유사도 기준으로 ChEMBL 골격을 먼저 정하고 해당 골격을 제외하고 BRICS를 선정했다. 562종 중 12종만 도킹했으므로 두 출처의 우열은 판단할 수 없다. CNNscore와 CNNaffinity는 같은 네트워크의 출력이며 독립 검증이 아니다. OHT를 이용해 영역과 유사도를 정했으므로 재도킹도 외부 검증은 아니다.
- 고정 수용체, 단일 리간드 상태를 사용했다. GNINA SDF 헤더의 2D 표시에도 실제 XYZ가 존재한다. RDKit이 3D로 읽으며 좌표를 다시 생성하지 않는다. study/poses.csv의 in_bounds는 OHT 중원자 범위에 각 축 6 Å를 더한 독립 검사다. CHEMBL1682834의 seed 137 세 번째 자세만 범위를 벗어났다. 순위에는 첫 자세만 쓴다.

## 보고서 재현

Windows PowerShell, Python 3.15, 맑은 고딕, Word 데스크톱 기준이다. 저장소 루트에서 아래 명령을 실행한다. 검증 중 오류가 발생하면 다음 단계로 넘어가지 않는다. 원본을 보관하고 새 복제본에서 실행한다. Python 최적화 옵션은 사용하지 않는다.

~~~powershell
$env:PYTHONUTF8='1'
python -m pip install -r skill/requirements.txt
python skill/integrity.py
python skill/audit.py
python skill/check.py
~~~

기존 Solar 원문을 그대로 조판하려면 아래에서 solar.py만 생략한다. 새 집필은 OpenCode CLI와 Upstage 계정의 Solar Pro 4 접근 권한이 필요하며 요금이 발생할 수 있다. opencode auth login으로 로컬 인증한다. 키는 저장소에 넣지 않는다.

~~~powershell
python skill/plots.py
python skill/solar.py
python skill/word.py
powershell -ExecutionPolicy Bypass -File skill/render.ps1
python skill/check.py
~~~

solar.py는 스킬과 검산한 표를 결합하고 외부 도구 권한을 차단한 상태에서 upstage/solar-pro4를 호출한다. 원문 및 입력 해시는 report/solar.json에 남는다. 본문은 Solar 응답을 그대로 사용한다. 표, 수식 표기, 제목 체계, 그림 설명, 참고 문헌은 word.py의 조판 양식이다. 새 응답은 문장과 페이지 구성이 달라질 수 있다. 오류가 있으면 SKILL.md와 .opencode의 동일 파일을 함께 고쳐 재생성한다. 현재 스킬의 구조 설명은 이 실험에 한정된다. 다른 후보로 바뀌면 구조 근거도 다시 검토한다. 원본 검사용 integrity.py는 재생성 전에만 사용한다.

## 전체 재계산

별도 복제본에 Python 3.12 가상환경 두 개를 만들고 아래처럼 실행한다. CPU 환경에서 GNINA 1.1 [Linux 바이너리](https://github.com/gnina/gnina/releases/download/v1.1/gnina)를 WSL Ubuntu의 ~/er-tools/gnina에 실행 가능하게 설치한다. SHA256은 cd5f12d88f63bef2f637ef183beb24f1620ba97944d88173b76fbd373e46d84f 이다. 기준 입력 OHT.sdf, OHT_ref.sdf와 receptor.pdbqt를 그대로 사용한다. 수용체 준비를 다시 시험하려면 repeat 전에 .prep/Scripts/python.exe skill/repair.py를 실행한다. 수소 배치 차이로 결과가 달라질 수 있다.

~~~powershell
$env:PYTHONUTF8='1'
uv venv --python 3.12 .graph
uv venv --python 3.12 .prep
uv pip install --python .graph/Scripts/python.exe -r skill/graph-requirements.txt
uv pip install --python .prep/Scripts/python.exe -r skill/prep-requirements.txt
python skill/screen.py
python skill/extra.py
python skill/evaluation.py
python skill/expand.py
.graph/Scripts/python.exe skill/graph.py
python skill/choose.py
python skill/repeat.py --control
python skill/repeat.py
python skill/audit.py --build
python skill/compare.py ../deep-learning1
~~~

마지막 인수는 원본 복제본의 경로다. compare.py는 ID, 판정, 순위를 정확히 비교하며 예측 절대오차 1e-6, 부동소수점 동률에 민감한 집계 지표 2e-5를 허용한다. 실행 시간은 제외한다. 이후 보고서 재현 순서를 따른다. 도킹 실패나 시드 누락 시 audit.py가 중지한다. 기존 1차 실험용 dock.py, results.py, control.py, overlay.py는 새 순위 생성에 사용하지 않는다.

자료 출처는 [MoleculeNet](https://moleculenet.org/datasets-1), [ChEMBL](https://www.ebi.ac.uk/chembl/), [3ERT](https://www.rcsb.org/structure/3ERT), [ADMET-AI](https://pypi.org/project/admet-ai/2.0.1/), [GNINA](https://doi.org/10.1186/s13321-021-00522-2)와 보고서 5쪽에 정리했다.
