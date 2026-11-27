import sys,copy
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path[:0]=[str(root/'vm'),str(root/'vm/style_sketch')]
import screenplay as S,horizontal as H
count=0
for src in (root/'scripts').glob('actions_*.txt'):
 beats,meta=S.parse(src.read_text());original=copy.deepcopy(beats)
 for theme in ('minimal','sketch','chibi','pastel','pixel'):
  for size in ((768,432),(432,768)):
   H.set_theme(theme);H.set_format(*size,1);H.use(beats,{},'off',meta['cast'])
   for i,b in enumerate(beats):
    for t in (0,.3,.55,.8,1):
     frame=H.render_beat(b,3,i*72,_at=t)[0]
     assert frame.shape[:2]==(size[1],size[0]);count+=1
 assert beats==original,'render mutated script'
print(count,'interaction render checks passed')

import visual_story as V, action_story as A
for src in (root/'scripts').glob('actions_*.txt'):
 beats,_=S.parse(src.read_text())
 for i,b in enumerate(beats[:-1]):
  scene=b['visual'];following=beats[i+1]['visual']
  for size in ((768,432),(432,768)):
   def resolve(sc,t):
    ob=V.values(sc,t,3,lambda _:0)
    return A.evaluate(sc,ob,V.positions(dict(sc,items=ob),size[1]>size[0]),size,t,3,lambda _:0)
   end,pos,_=resolve(scene,1);nxt,npos,_=resolve(following,0)
   for key in pos:
    assert abs(pos[key][0]-npos[key][0])<.001 and abs(pos[key][1]-npos[key][1])<.001,(src.name,key,pos[key],npos[key])
   for action in scene['actions']:
    if action['kind'] in ('pour','spill'):
     a,c=action['who'],action['target']
     assert abs(end[a]['value']+end[c]['value']-scene['items'][a]['value']-scene['items'][c]['value'])<.001
print('Endpoint continuity and fluid conservation passed')
