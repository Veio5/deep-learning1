"""Negative checks with no edits to the submission files."""
import quality as q
from unittest.mock import patch
from rank112 import E,F,read,pd
old=pd.read_csv(E/'history/study/flow.csv')
assert old.iloc[-1].ChEMBL!=q.flow().loc[11,'ChEMBL']
def negative(name,changed):
 with patch.object(q,'read',side_effect=lambda n:changed if n==name else read(n)):
  try:q.check()
  except AssertionError:return
  raise AssertionError(name+' mismatch accepted')
if __name__=='__main__':
 q.check()
 for name,col in [('flow_final','ChEMBL'),('qc_poses','energy'),('scenarios','meanRank')]:
  a=read(name)
  if name=='flow_final':a.loc[11,col]=old.iloc[-1].ChEMBL
  else:a.loc[0,col]+=0.01
  negative(name,a)
  print(name,'rejected altered values')
 from pathlib import Path
 original=Path.read_bytes
 with patch.object(Path,'read_bytes',lambda x:original(E/'history/study/flow.png') if x==F/'flow_final.png' else original(x)):
  try:q.check()
  except AssertionError as e:assert 'flow pixels' in str(e)
  else:raise AssertionError('old flow image accepted')
 print('old image rejected')
