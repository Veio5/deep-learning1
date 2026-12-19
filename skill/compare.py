"""Compare another checkout, including numeric drift but excluding run time."""
from audit import *
import sys
other=Path(sys.argv[1]).resolve()/'experiment/history'
for name in ['paired_test','MMP_test','metrics','enrichment','study/parents','study/library','study/admet','study/decisions','study/selected','study/redock','study/poses','study/ranking','study/sensitivity','study/candidates']:
 a=pd.read_csv(E/(name+'.csv'));b=pd.read_csv(other/(name+'.csv'))
 assert list(a)==list(b) and a.shape==b.shape,name
 diff=0
 for k in a:
  if a[k].dtype.kind=='f' and k not in ['sumRank','order','seed42','seed137','seed2026']:
   tol=2e-5 if name in ['metrics','enrichment'] else 1e-6
   np.testing.assert_allclose(a[k],b[k],rtol=0,atol=tol,err_msg=name+'/'+k)
   diff=max(diff,(a[k]-b[k]).abs().max())
  else:pd.testing.assert_series_equal(a[k],b[k])
 print(name,len(a),diff,flush=True)
assert (S/'model_hashes.txt').read_bytes()==(other/'study/model_hashes.txt').read_bytes()
