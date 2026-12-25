"""scripts/all.txt (a short way to write skits) -> one json per video. Run: python studio/compile.py"""
import json,re
from pathlib import Path
D=Path(__file__).parent/'scripts'; W=json.loads((D/'example.json').read_text(encoding='utf8')); wal=next(c for c in W['cast'] if c['id']=='wallet')
OBJ='wallet piggy card phone tablet loan bed tread knee back stomach chicken'.split(); OB={k:v for k,v in wal.items() if k in('stand','y','s')}
S=[];s=None
def val(v):
    try: return float(v) if '.' in v else int(v)
    except ValueError: return v
for ln in (D/'all.txt').read_text(encoding='utf8').splitlines():
    if not ln.strip(): continue
    if ln[:2]=='# ':
        n,slug,title,st,opt,tempo,desc,tags=ln[2:].split('|'); s=dict(slug=f'{n}-{slug}',title=title,set=st,setOpt={'night':1} if opt=='night' else {},extra={},tempo=int(tempo),cast=[],lines=[],desc=desc,tags=tags.split(',')+['comedy','animation','shorts']); S.append((n,s)); continue
    if ln[:2]=='C ':
        id,x,mood,*r=ln[2:].split(); c=dict(id=id,x=int(x),mood=mood,**(OB if id in OBJ else {}))
        for q in r:
            if '=' in q: k,v=q.split('=',1); c[k]=val(v)
            else: c['do']=q
        s['cast'].append(c); continue
    if ln[:2]=='X ':
        k,v=ln[2:].split('=',1); s['setOpt' if k in('sign','time') else 'extra'][k]=val(v); continue
    p=ln.split('|',2); who,mood,do,shot=p[0].split(); l=dict(who=who,text=p[1],mood=mood,do=do,shot=shot); ev=[]; g=dict(sfx=None,shake=None,set=None); sty={}
    for m in (p[2].split(';') if len(p)>2 else []):
        k,_,v=m.partition('=')
        if k in('gap',): l[k]=float(v)
        elif k=='take': l['take']=int(v)
        elif k=='to': l['to']=v
        elif k=='enter': l['enter']=1
        elif k=='prop': l['prop']=None if v=='-' else v
        elif k[:2]=='r.':
            q=v.split(','); l.setdefault('react',{})[k[2:]]={'mood':q[0],'do':q[1],**({'x':int(q[2])} if len(q)>2 and q[2] else {}),**({'prop':None} if len(q)>3 else {})}
        elif k[:6]=='state.': g['set']={k[6:]:1}
        elif k=='hook': ev.append(dict(type='hook',text=v,d=2.9))
        elif k=='stamp': ev.append(dict(type='stamp',text=v,d=2.5))
        elif k=='tag': ev.append(dict(type='tag',text=v,d=2.4))
        elif k=='num': a,_,b=v.partition('~'); ev.append(dict(type='num',text=a,sub=b,d=3,size=min(210,int(1500/max(5,len(a))))))
        elif k=='list':
            t,*R=v.split('~'); ev.append(dict(type='list',title=t,rows=[r.split(':') for r in R],d=7))
        elif k=='vote': q,a,b=v.split('~'); ev.append(dict(type='vote',q=q,qs=min(74,int(1500/len(q))),a=a,b=b,d=9))
        elif k=='ask': ev.append(dict(type='ask',text=v,d=9))
        elif k in('sfx',): g['sfx']=v
        elif k=='shake': g['shake']=1
        elif k=='vat': ev[-1]['at']=float(v)
        elif k in('step','size'): sty[k]=float(v)
        elif k=='color': sty[k]=v
        else: raise SystemExit((ln,k))
    if any(e['type'] in('vote','ask') for e in ev) and not g['sfx']: g['sfx']='thud'
    g={k:v for k,v in g.items() if v}
    if ev: ev[0].update(sty); (ev[0] if ev[0]['type']!='hook' else ev[0]).update(g)
    elif g: ev=[dict(type='none',**g)]
    if ev: l['ev']=ev
    s['lines'].append(l)
for n,s in S:
    left={c['id'] for c in s['cast'] if c['x']<350 and len(s['cast'])>2}
    for c in s['cast']:
        if c['id'] in left: c['propSide']=-1
    for l in s['lines']:
        if l.get('prop') and l['who'] in left: l['propSide']=-1
    ids={c['id'] for c in s['cast']}; assert all(l['who'] in ids and set(l.get('react',{}))<=ids and l.get('to','cam') in ids|{'cam'} for l in s['lines']),n
    (D/f'{n}.json').write_text(json.dumps(s,ensure_ascii=False,indent=1),encoding='utf8')
print(len(S),'scripts,',sum(len(s['lines']) for _,s in S),'lines; words',[sum(len(l['text'].split()) for l in s['lines']) for _,s in S]); print(OB)
