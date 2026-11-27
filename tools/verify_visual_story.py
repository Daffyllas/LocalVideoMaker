import sys,json,copy,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'vm'),str(ROOT/'vm/style_sketch')]
import screenplay as S,horizontal as H,visual_story as V
from PIL import Image
out=Path(os.environ.get('VM_TEST_OUTPUT', str(ROOT/'out/visual-verification')));out.mkdir(parents=True,exist_ok=True)
checks=0
base='TITLE: Test\nCAST: juliane | skirt | long | black | tan\n[scene sky]\n[stage] juliane\n'
b,m=S.parse(base+'NARRATOR (shock, falling): She fell.\n');assert b[0]['chars'][0][2:]==('falling','shock');assert m['narrator_body'] is None;checks+=1
b,m=S.parse(base+'[stage] juliane, sam\nNARRATOR (shock, falling): She fell.\n');assert m['visual_warnings'];checks+=1
b,m=S.parse(base+'[act] juliane falling shock\nNARRATOR: She fell.\n');assert b[0]['chars'][0][2:]==('falling','shock');checks+=1
for source in sorted((ROOT/'scripts').glob('explain_*.txt')):
 b,m=S.parse(source.read_text(encoding='utf-8'));snap=copy.deepcopy(b)
 for style in ('minimal','chibi','sketch','pastel','pixel'):
  H.set_theme(style);H.use(b,{},'off',m['cast'])
  for w,h in ((640,360),(360,640)):
   H.set_format(w,h,1)
   for i,beat in enumerate(b):
    for t in (0,.5,1):
     fr=H.render_beat(beat,2,i*48,_at=t)[0];assert fr.shape==(h,w,3);checks+=1
     if style=='minimal' and i==1 and t==.5:
      Image.fromarray(fr).save(out/f'{source.stem}-{w}.png')
 assert b==snap,'render changed saved beat state'
# Persistent values and deterministic random-access evaluation.
b,m=S.parse('TITLE: T\n[visual compare] T\n[item] a | A | bar | 100\n[animate] a | value | 20 | 0 | 100\nNARRATOR: It shrinks.\nNARRATOR: It stays.\n[visual off]\nNARRATOR: Normal.\n')
assert V.values(b[0]['visual'],0,2,lambda _:0)['a']['value']==100
assert V.values(b[0]['visual'],1,2,lambda _:0)['a']['value']==20
assert b[1]['visual']['items']['a']['value']==20 and 'visual' not in b[2];checks+=3
for directive in ('[item] a | duplicate | bar','[animate] missing | x | 20','[animate] a | bogus | 4','[animate] a | value | nan','[animate] a | value | 50 | 90 | 10','[animate] a | value | 50 | @absent | 100','[connect] a | missing','[attach] a | a | 0 | 0'):
 try:S.parse('TITLE: T\n[visual board] T\n[item] a | A | box\n'+directive+'\nNARRATOR: Test.\n')
 except S.ScriptError:checks+=1
 else:raise AssertionError(directive)
print(checks,'visual storytelling checks passed')
