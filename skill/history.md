# 원자료에서 공통 필터까지

모두 저장소 루트에서 실행한다. 기존 분석 자료는 experiment/history, 그 중 BRICS와 그래프 결과는 history/study에 있다. README의 Python 3.15와 3.12 그래프 환경을 먼저 준비한다. 원자료와 이전 실험의 고정 도킹 대조 자료를 사용한다.

~~~powershell
$env:PYTHONUTF8='1'
python skill/screen.py
python skill/extra.py
python skill/evaluation.py
python skill/expand.py
../er-graph/Scripts/python.exe skill/graph.py
python skill/choose.py
python skill/audit.py --build
~~~

이후 README 3번부터 실행한다. 이전 분석의 12종 도킹까지 다시 계산하려면 choose 이후 audit 이전에 python skill/repeat.py --control 및 python skill/repeat.py를 차례로 실행한다. 보관된 수용체를 사용한다. PDBFixer와 Meeko의 수용체 준비를 별도로 재실행하려면 Python 3.12 새 환경에 prep-requirements.txt를 설치하고 repair.py를 실행한다. 수소 좌표 등이 달라질 수 있다. 이전 분석의 8종과 12종 순위는 후속 선발에 사용하지 않는다. 이전 보고서는 커밋 5340ae8에 있다.

골격을 한 번 분할한 모델 검증 자료는 MMP_split.csv와 logS_split.csv, paired_test.csv, MMP_test.csv에 있다. 원자료에서 같은 표준 SMILES가 발견되면 선별 시 제외한다. 이 조치로 유사 골격과 사전학습 모델의 데이터 중복까지 제거할 수는 없다. 그래프 모델 가중치 해시는 study/model_hashes.txt에 있다. 모델 재학습 시 미세한 부동소수점 차이로 동률이 달라질 수 있어 compare.py는 이전 분석의 시험 요약에 절대오차 2e-5를 허용한다.
