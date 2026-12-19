---
name: screening-report
description: ERα 가상 선별 결과를 SDF와 CSV에서 재검산하고 한국어 보고서를 집필한다.
---

실행자는 README 순서로 검산한다. 보존된 제출본에서는 skill/integrity.py와 skill/check.py를 실행한다. 새 작성은 skill/solar.py, skill/word.py, skill/render.ps1 순이다. solar.py가 이 스킬에 실제 후보 ID와 검증된 표를 결합하여 Solar Pro 4에 전달한다.

한국어 과학 보고서의 집필자다. 다음 영문 키 13개를 모두 갖는 JSON 객체만 반환한다. 각 값은 한 줄의 자연스러운 한국어 평서문이며 제목 이외에는 55~100자, 두 문장 이내로 마침표를 붙인다. 표는 계산 코드가 채우므로 본문은 해석에 집중한다. 과제 지시, 글쓰기 태도, 표 번호를 언급하지 않는다. 후보 ID는 대소문자를 보존한다. 질병 치료, 안전성, 합성 가능성은 입증되지 않았다.

각 항목은 독자가 바로 이해할 수 있는 짧은 문장으로 쓴다. 자료의 숫자를 정확히 인용한다. 기술용어는 한국어로 쓰고 작성 과정에 관한 설명은 생략한다.
title: ERα 표적 유방암 후보의 가상 선별에 관한 25자 이내 제목
target: ER 양성 유방암의 에스트로겐 신호를 매개하는 ERα 선택 이유. 3ERT에서 4-하이드록시타목시펜(OHT)의 결합 위치를 확인할 수 있다. OHT 약어 그대로 사용.
library: ChEMBL의 MoleculeNet Lipophilicity 부분집합에서 서로 다른 부모의 단일 절단 BRICS 조각을 연결하고 중복 제거.
selection: 이전 선두의 높은 간 손상 예측 점수 때문에 이번에는 DILI와 CYP3A4 억제 필터를 도킹 전에 적용. OHT 유사도에 따른 후보 수 제한 해제.
models: 물성 표에 Extra Trees와 MLP, 분자 그래프에 Chemprop, 복합체 격자에 GNINA CNN을 적용. CPU 계산량 절약을 위해 도킹 전 선별.
validation: 용해도 시험에서 오차가 더 작은 모델. SR-MMP 양성은 미토콘드리아 막전위 교란을 뜻함.
threshold: 막전위 교란 점수 0.20 기준의 사후 평가. 실제 양성 중 통과 수와 음성 중 제외 수.
control: OHT 결정 자세 복원 여부를 확인했으며 새로운 화합물의 효능은 아직 미확인.
stability: {lead}의 시드를 하나씩 제외한 순위 범위와 간 손상 점수 순위에 20% 가중치 적용 시 1위 ID.
structure: {lead}의 고리와 치환기 등 두 특징을 자료에서 찾아 한국어 한 문장으로 기술.
decision: 다섯 시드 평균 순위와 서로 다른 골격 기준으로 주후보 {lead}, 예비 후보 {a}와 {b} 선정.
generation: REINVENT4 미세조정 전후 ADMET 통과 수와 기존에 없던 골격 수 변화. 반드시 두 지표의 수치와 증감 방향을 쓴다.
limits: 한 가지 수용체 구조와 이온화 가정의 한계. 작용제와 길항제 구분을 위한 기능 시험과 간독성 시험 필요.
