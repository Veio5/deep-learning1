from rank112 import *
from contacts import generate
import json
root=E.parent
def extra():
 g=read('generated');u=read('extra');a=read('extra_admet')
 assert set(u[u.status=='pass'].id)==set(a.id)
 v=u.merge(a,on=['id','key'],validate='1:1')
 v['pass_all']=(v.HIA_Hou>=.5)&(v.hERG<.5)&(v.AMES<.5)&(v.DILI<.5)&(v.CYP3A4_Veith<.5)
 rows=[]
 for arm,d in g.groupby('arm'):
  x=d[d.status=='new'];assert set(x.key)==set(u[u.arm==arm].key)
  rows.append([arm,len(d),len(x),x[x.new_core].core.nunique(),x.similarity.mean(),(v.arm==arm).sum(),((v.arm==arm)&v.pass_all).sum()])
 return v,pd.DataFrame(rows,columns=['arm','total','unique','cores','sim','local','graph'])
def tests():
 t=pd.read_csv(E/'history/MMP_test.csv')
 return pd.DataFrame([[th,*[int(((t.actual==y)&((t.prediction<th)==passed)).sum()) for y in (0,1) for passed in (True,False)]] for th in [.15,.2,.25]],columns=['cut','TN','FP','FN','TP'])
def validate():
 import audit
 audit.verify()
 
 for n,d in zip(['contacts','groups','extra_join','generation','cutoffs'],[*generate(),*extra(),tests()]):
  pd.testing.assert_frame_equal(read(n),d.reset_index(drop=True),check_dtype=False,rtol=1e-8,atol=1e-9)
 out=verify()
 v=read('extra_join').query('pass_all==True')
 a=raw(v.id,[42],'extra_dock')
 pd.testing.assert_frame_equal(a,read('extra_poses'),rtol=1e-9,atol=1e-9)
 runs=read('extra_runs')
 assert len(runs)==len(v) and (runs.code==0).all() and (runs.poses==3).all()
 assert set(runs.id)==set(v.id)
 return out
def prompt():
 import quality
 quality.check()
 o=validate();p=o['picks']
 c=read('contacts')
 z=c[c.id==p.id.iloc[0]].groupby('residue').seed.nunique().sort_values(ascending=False)
 g=read('generation');t=tests().iloc[1];v=pd.read_csv(E/'history/comparison.csv').iloc[0]
 a=p.filter(regex='^drop').iloc[0];w=o['ranking'].sort_values('riskRank').iloc[0]
 groups=' / '.join(read('groups').groups.iloc[0].split(' / ')[:2]).replace('cyclic imide','고리형 이미드').replace('geminal difluoride','같은 탄소에 결합한 두 플루오린 원자').replace('amide','아마이드').replace('fluorine','불소')
 sc=read('scenarios').pivot(index='id',columns='rule',values='meanRank')
 y=read('qc_poses').query("folder=='quality' and seed==137 and pose==1").sort_values('energy').iloc[-1]
 facts=[
 f'시드 137 재실행: {y.id} 첫 자세 에너지 {y.energy:+.2f} kcal/mol, 최소 거리 {y.distance:.3f} Å. 입체 충돌 가능성만 시사.',
 '평균 순위 비교 (작을수록 우선): '+str([(i,sc.loc[i,'original'],sc.loc[i,'no42'],sc.loc[i,'geometry']) for i in p.id])+' 순서대로 원래 기준, 시드 42 제외, 사후 품질 필터. 본래 순위 유지.',
 f'미세조정 전후 112종과의 최대 유사도 평균 {g.sim[0]:.3f}에서 {g.sim[1]:.3f}.',
 f'용해도 평균 절대 오차: 트리 {v.ET_MAE:.3f}, MLP {v.MLP_MAE:.3f}.',
 f'막전위 교란 점수 0.20 기준: 실제 양성 {int(t.FN)}건 통과, 음성 {int(t.FP)}건 제외.',
 f'주후보 {p.id[0]} 구조 특징: {groups}.',
 f'시드를 하나씩 빼면 주후보 {p.id[0]}의 순위는 {a.min():.0f}~{a.max():.0f}위. 간 손상 점수 순위에 20% 가중치 적용 시 {w.id} 1위.',
 f'REINVENT4 미세조정 전후: ADMET 통과 {g.graph[0]}종에서 {g.graph[1]}종, 기존 목록에 없던 골격 {g.cores[0]}개에서 {g.cores[1]}개.',
 '주후보 인접 잔기 '+str(z.head(4).to_dict())]
 return '\n'.join(['연구 관찰 자료',*facts,
 (root/'skill/screening-report/SKILL.md').read_text(encoding='utf-8-sig').replace('{lead}',p.id[0]).replace('{a}',p.id[1]).replace('{b}',p.id[2])])
if __name__=='__main__':
 for n,d in zip(['extra_join','generation','cutoffs'],[*extra(),tests()]):d.to_csv(F/(n+'.csv'),index=False)
 if (F/'extra.csv').exists() and (F/'extra_dock').is_dir() and len(list((F/'extra_dock').glob('*_42.sdf')))==len(read('extra_join').query('pass_all==True')):
  v=read('extra_join').query('pass_all==True')
  raw(v.id,[42],'extra_dock').to_csv(F/'extra_poses.csv',index=False)
 print(read('generation'));print(tests())
