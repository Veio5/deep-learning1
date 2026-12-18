from audit import *
def prompt():
 lead=verify()
 a=read('ranking')
 mol=Chem.MolFromSmiles(a.key.iloc[0])
 groups=[k for k,v in {'벤젠 고리':'c1ccccc1','에스터':'[CX3](=O)O[#6]','카복실산':'C(=O)[OH]','아마이드':'C(=O)N','에터':'[C,c;!$(C=O)]O[C,c;!$(C=O)]','설폰':'[#6]S(=O)(=O)[#6]','설폰아마이드':'S(=O)(=O)N','케톤':'[#6][CX3](=O)[#6]'}.items() if mol.HasSubstructMatch(Chem.MolFromSmarts(v))]
 return '\n'.join(['연구 자료, 종합 선두 '+lead+' 작용기 '+str(groups),
 a[['id','key','logP','TPSA','order','seed42','seed137','seed2026','CNNscore','CNNaffinity','DILI','CYP3A4_Veith']].round(5).to_csv(index=False),
 'DILI < 0.5 추가 시 기존 도킹군 중 잔류 '+str(a[a.DILI<.5].id.tolist()),
 '기존 순위 순서와 새 판정',read('history')[['id','logS','MLP','decision']].round(5).to_csv(index=False),
 *[read(n).round(5).to_csv(index=False) for n in ['flow','sensitivity','redock','../comparison','../enrichment']],
 (root/'skill/screening-report/SKILL.md').read_text(encoding='utf-8-sig').format(winner=lead,prior=read('history').id.iloc[0],alt=a[a.DILI<.5].id.iloc[0]),
 f"sensitivity: 이전 선두 {read('history').id.iloc[0]} 트리 통과, MLP 미달로 보류. stability: {lead} 시드별 순위 {list(a.iloc[0][['seed42','seed137','seed2026']].astype(int))}. lead: {lead}. tradeoff: 선두 간 손상 점수 높음, 기준 추가 시 {a[a.DILI<.5].id.iloc[0]}만 잔류, 도킹 최하위."])
