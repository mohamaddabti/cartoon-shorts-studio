"""covers.py [ids] - draws covers (thumbnails) -> videos/<slug>/build/cover_new.jpg (build the video first). Words, faces and colours are in the list C."""
import sys
import json
from pathlib import Path
import render
V2=Path(__file__).resolve().parent; ROOT=V2.parent
def a(id,mood,x,s=2.2,do='idle',**k): return dict(id=id,mood=mood,x=x,s=s,do=do,**k)
def g(mood,x=800,s=1.85,do='idle',**k): return a('greg',mood,x,s,do,**k)
LL,LR=dict(look=[.9,0],turn=.8),dict(look=[-.9,0],turn=-.8)
def B(t,x=890,y=1500,**k): return dict(t=t,x=x,y=y,**k)
def c(n,bg,text,*cast,badge=None,**k): return n,dict(bg=bg,text=text,cast=list(cast),badge=badge,**k)
C=dict([
c('example','purple',["WE NEED","#TO TALK"],g('nervous',857,1.9,**LR),a('wallet','angry',305,1.7,'crossed',**LL)),
])
if __name__=='__main__':
    ids=sys.argv[1:] or sorted(C); D={i:V2/'videos'/json.loads((V2/'scripts'/f'{i}.json').read_text(encoding='utf-8'))['slug'] for i in ids}
    def save(i,b): (D[ids[i]]/'build'/'cover_new.jpg').write_bytes(b)
    render.run(dict(covers=[C[i] for i in ids],n=len(ids)),save,300)
    from PIL import Image
    s=Image.new('RGB',(1890,420*-(-len(ids)//8)))
    for k,i in enumerate(ids): s.paste(Image.open(D[i]/'build'/'cover_new.jpg').resize((232,412)),((k%8)*236,(k//8)*420))
    s.save(V2/'lab'/'covers.jpg',quality=92)
