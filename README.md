# ER 양성 유방암의 ERα 결합 후보 선별

[Word 제출본](report/final.docx) · [PDF](report/final.pdf) · [지침](skill/screening-report/SKILL.md) · [전체 추적](experiment/audit.csv)

## 제출본 재현

Windows, Python 3.15, Word와 맑은 고딕에서 실행했다. 먼저 저장소 루트에서 다음 두 명령을 실행한다.

    python -m pip install -r skill/requirements.txt
    python skill/audit.py

검산에 실패하면 원인을 고치기 전에는 보고서를 생성하지 않는다. audit.csv에서 representative=True가 골격 대표이며 status=dock이 도킹 입력이다. 순서대로 정렬된 골격 대표 첫 세 ID와 최종 순위의 첫 세 ID는 다르다. audit.py는 해시와 단계별 계산을 함께 검사한다.

OpenCode의 /skills에서 screening-report를 확인한다. opencode.json의 skills.paths와 .opencode/skills 등록본을 사용한다. 스킬을 고쳤다면 두 사본을 동기화한다. 새 본문을 만들 때는 별도 복사본에서 Upstage 인증 후 다음 첫 명령을 실행한다. API 요금이 발생할 수 있다. 저장된 원문으로 조판할 경우 첫 줄은 건너뛴다.

    python skill/solar.py
    python skill/word.py
    ./skill/render.ps1
    python skill/check.py

solar.py가 검산 후 스킬과 실험 수치를 새 Solar Pro 4 세션으로 보낸다. report/solar.json에 응답과 입력 해시를 남긴다. word.py는 응답 문자열을 바꾸지 않고 수치 표·그림과 조판한다. 내용은 스킬을 통해서만 수정한다. 수치와 ID가 재현 대상이다. check.py는 상위 폴더에 페이지별 검토 이미지를 만든다.

## 원 계산 재실행

별도 복사본의 빈 experiment에 3ERT.pdb, Lipophilicity.csv, delaney-processed.csv, tox21.csv.gz만 복사한다. WSL Ubuntu의 /tmp/gninaER에는 [GNINA 1.1](https://github.com/gnina/gnina/releases/download/v1.1/gnina) 실행 파일을 준비한다. skill 아래 screen.py → control.py → dock.py → extra.py → results.py → overlay.py 순으로 실행한다. 계산 환경에 따라 수치나 그림 파일의 바이트가 달라질 수 있다. 제출본 SHA256SUMS를 그대로 새 실험에 쓰지 않는다. 재계산 후 새 결과를 원본과 대조하고 새로운 제출본을 만들 때만 별도 기준을 설정한다.

## 데이터와 한계

[RCSB 3ERT](https://www.rcsb.org/structure/3ERT), [NCI 호르몬요법](https://www.cancer.gov/types/breast/breast-cancer-treatment/hormone-therapy), [UniProt ESR1](https://www.uniprot.org/uniprotkb/P03372/entry), [NCI 레트로졸](https://www.cancer.gov/about-cancer/treatment/drugs/letrozole)로 표적과 대안의 차이를 검토했다. 3ERT는 변이 특이 구조가 아니다. DBREF와 SEQADV, REMARK 470을 함께 확인한다.

[DeepChem](https://deepchem.readthedocs.io/en/stable/api_reference/moleculenet.html)의 [ChEMBL 부분집합](https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/Lipophilicity.csv), [Tox21](https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz), 수업용 Delaney 데이터를 사용했다. ChEMBL 유래 자료는 CC BY-SA 3.0이다. logD 실측값은 쓰지 않았다. 물성은 MW, logP, TPSA, HBD, HBA, 회전 결합 수, 고리 수, Fsp3이다. RF에는 반경 2, 1024비트 지문을 추가했다. SR-MMP 양성은 막전위 저하 신호다. 흡수와 대사는 평가하지 않았다.

수업 예시의 Ro5 위반 1개 이하를 적용하면 중복 제거 후 3,780종이다. 이 연구의 물성 기준은 위반 0개에 분자량·logP 하한과 TPSA 상한을 추가했다. 골격 없는 분자는 빈 골격으로 묶는다. OHT 유사도 내림차순, 동률은 ID 오름차순이다. keep은 CPU 예산 밖의 골격 대표다. 비교용 MLP는 표준화 후 은닉층 32·16, seed 42로 학습했다. 추가 모델은 기존 선별을 바꾸지 않았다.

기존 8종 도킹 원자료는 보존하고 같은 설정의 OHT 대조 실험을 사후에 추가했다. GNINA는 CPU 2스레드씩 최대 4건을 동시에 처리했다. OHT의 이중결합 배치는 결정 좌표에서 결정하고 새 좌표를 생성했다. 대칭을 고려한 중원자 RMSD는 수용체 좌표계에서 추가 정렬 없이 계산했다. 2 Å는 해석을 돕는 참고선이다. 모든 후보에서 방향족 결합 인식 경고가 있었고 수용체 누락 원자를 복원하지 않았다. 경고는 실패와 따로 기록했다. 단일 구조·단일 시드 결과로 임상 효과를 판단할 수 없다.
