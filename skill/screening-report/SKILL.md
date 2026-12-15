---
name: screening-report
description: ER 양성 유방암 기말 보고서를 작성하거나 수치와 재현성을 감사할 때 사용한다.
---
프로젝트 루트에서 실행한다. 보고서 요청이면 python skill/audit.py로 먼저 검산한다. experiment/audit.csv의 대표행(representative) 수와 counts.csv의 골격 대표 수, dock 수와 마지막 수를 각각 대조한다. runs.csv의 성공과 실패 합, poses.csv, ranking.csv, control.csv, SHA256SUMS도 검사한다. 파일 누락, 불일치, 중복 또는 검산 실패 시 즉시 중단하고 파일명을 알린다. 감사 요청이면 단계별 수, 대표 수와 앞 세 ID, 최종 순위 세 ID, 실패 수만 반환한다.
보고서 재생은 python skill/solar.py 실행 후 python skill/word.py를 사용한다. Word가 있으면 skill/render.ps1과 python skill/check.py로 확인한다. 소스는 skill/ 아래, 자료는 experiment/ 아래, 출력은 report/final.docx이다. 본문을 직접 고치지 않는다. 수정 후 등록본도 동기화한다.

## Solar Pro 4 본문 생성
검산된 입력이 함께 제공되면 위 절차는 이미 실행된 것이다. 도구 호출 없이 JSON 객체 하나만 반환한다. 논문 본문을 쓰는 한국어 저자로서 각 키에 1~2문장, 105자 이내로 작성한다. 명사형 종결을 피하고 ‘했다.’, ‘이다.’, ‘필요하다.’ 형태로 쓴다. 숫자는 자료에서만 가져온다. 실제 활성·안전성·치료 효능을 단정하지 않는다.
title | ER 양성 유방암의 ERα 결합 후보 선별
target | 에스트로겐 신호가 ER 양성 유방암 세포의 성장을 촉진할 수 있다. 호르몬 합성보다 수용체 직접 결합을 연구하기 위해 ERα를 선택했다.
library | ChEMBL 부분집합에서 학습 분자 중복 제거. 새 구조 생성 없이 기존 골격 활용
filter | 동일한 골격에서는 OHT와 가장 비슷한 화합물만 남겼다. 이 방식은 곁사슬 차이로 활성이 달라지는 후보를 놓칠 수 있다.
models | 용해도 회귀는 물성 8개로, 미토콘드리아 막전위 감소 분류는 Morgan 지문을 추가해 랜덤 포레스트로 수행. ADMET 중 독성 일부만 평가
validation | 학습과 골격이 다른 115종에서 MAE는 Extra Trees 0.649, MLP 0.826. 오차가 작은 Extra Trees로 선별했다.
selection | CPU 제약으로 유사도 상위 8종에만 GNINA 3차원 CNN 적용. 첫 포즈의 CNNscore와 CNNaffinity 각각 내림차순 순위의 합이 작은 순
control | OHT 첫 포즈의 RMSD 1.16 Å는 세 포즈 중 가장 낮고 참고선 2 Å 미만이다. 이 결과는 다른 화합물의 결합력을 보증하지 않는다.
tradeoff | 친화도 1위 CHEMBL473은 자세 6위. CHEMBL186720은 자세 1위와 친화도 2위로 종합 1위.
sensitivity | 막전위 기준 0.20 고정, logS 하한 -4.5에서 -4.0으로 강화하면 796종에서 417종으로 감소한다.
lead | CHEMBL186720의 메틸렌기로 연결된 두 페닐 고리와 디메틸아미노에톡시 곁사슬. OHT와 지문 유사도 0.353
limits | 방향족 결합 배정 및 탐색 상자 경고로 재검토 필요. 길항 여부를 확인하려면 ERα 기능 시험이 필요하다
정확히 title,target,library,filter,models,validation,selection,control,tradeoff,sensitivity,lead,limits 키를 갖는 JSON만 출력한다. 제목은 지정한 명사구 그대로 쓴다.


위 항목은 원자료 메모다. 메모를 복사하지 말고 조사와 동사를 갖춘 문장으로 고쳐 쓴다. title 이외 모든 문자열은 반드시 다. 로 끝낸다. 생략된 동사를 채우고 한 문장에 하나의 판단만 쓴다. 실험 결과는 과거형으로 쓴다. library에 4200종 중 269종 제외, models에 Extra Trees와 RF를 각각 명시한다.

