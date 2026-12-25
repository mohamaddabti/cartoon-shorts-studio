"""build.py - script -> voices -> timeline -> video.   Run with:  studio.bat example
Options: --voices (only make voices)  --stills (contact sheet only)  --greg me (Greg speaks with your voice from my_voices/me.wav)  --silent (no voices needed: a quick look test)"""
import sys, json, hashlib, argparse, subprocess
from pathlib import Path
V2=Path(__file__).resolve().parent; ROOT=V2.parent; sys.path[:0]=[str(ROOT),str(V2)]
import numpy as np
import config, numscore
from engine import audio
SR=audio.SR; FPS=30
# acting: exaggeration, cfg, tempo
ACT={'greg':(.68,.45,1.10),'nina':(.6,.45,1.08),'mom':(.6,.45,1.06),'dad':(.62,.45,1.04),'nana':(.75,.45,1.0),'dave':(.8,.4,1.08),'boss':(.65,.45,1.06),'vic':(.7,.45,1.05),
     'wallet':(.72,.42,1.08),'rent':(.6,.5,1.03),'piggy':(.75,.45,1.05),'card':(.55,.5,1.0),'phone':(.5,.5,1.06),'judge':(.62,.5,1.03),
     'kid':(.7,.45,1.04),'ricky':(.72,.45,1.08),'kyle':(.7,.45,1.08),'agent':(.72,.45,1.08),'uncle':(.65,.45,1.05),'cashier':(.65,.45,1.07),'tax':(.52,.5,1.04),'oldgreg':(.68,.45,1.05),'tablet':(.55,.5,1.06),'loan':(.72,.45,1.06),
     'bed':(.5,.5,1.02),'tread':(.7,.45,1.06),'knee':(.7,.45,1.07),'back':(.65,.45,1.05),'stomach':(.75,.45,1.07),'chicken':(.72,.45,1.06)}
UP={'angry','shocked','happy','plead'}; DOWN={'dead','annoyed','smug','sus'}
def ref(who,greg): return (ROOT/'my_voices'/'me.wav') if who=='greg' and greg=='me' else V2/'voices'/f'{who}.wav'
def key(ln,greg): return hashlib.sha1(f"{ln['who']}|{ln['text']}|{ln.get('mood')}|{greg if ln['who']=='greg' else ''}|{ln.get('take',0)}".encode()).hexdigest()[:12]
def voices(s,d,greg):
    todo=[l for l in s['lines'] if not (d/'takes'/f"{l['who']}_ai_{key(l,greg)}.wav").exists()]
    if not todo: return
    import torch; from engine import clonevoice as cv
    m=cv._load(); (d/'takes').mkdir(parents=True,exist_ok=True)
    for l in todo:
        ex,cfg,_=ACT[l['who']]; ex+= .14 if l.get('mood') in UP else -.1 if l.get('mood') in DOWN else 0
        txt=cv.speakable(l['text']); best=None; tmp=d/'takes'/'_t.wav'
        for a in range(5):
            torch.manual_seed(int(key(l,greg)[:7],16)+a)
            w=m.generate(txt,language_id='en',audio_prompt_path=str(ref(l['who'],greg)),exaggeration=ex,cfg_weight=cfg,temperature=.75).squeeze().cpu().numpy().astype(np.float32)
            w=cv._trim_end(w,m.sr); audio.write_wav(tmp,w,m.sr); h=audio.transcribe_words(tmp,txt) or []
            c=cv._crop_tail(w,m.sr,h,l['text'])
            if c.size!=w.size: w=c; audio.write_wav(tmp,w,m.sr); h=audio.transcribe_words(tmp,txt) or h
            said=' '.join(q for *_,q in h); sc=numscore.score(said,l["text"]); 
            if len(w)/m.sr>(.6+len(txt.split())*.45)*1.6: sc+=2
            if best is None or sc<best[0]: best=(sc,w,said)
            if sc==0: break
        tmp.unlink(missing_ok=True); audio.write_wav(d/'takes'/f"{l['who']}_ai_{key(l,greg)}.wav",best[1],m.sr)
        print(('OK   ' if best[0]==0 else f'CHECK({best[0]}) heard "{best[2]}" <-'),l['who'],l['text'],flush=True)
def wide(x):
    hop=SR//FPS; out=[]
    for i in range(max(1,len(x)//hop)):
        f=np.abs(np.fft.rfft(x[i*hop:(i+1)*hop]*np.hanning(hop))); fr=np.fft.rfftfreq(hop,1/SR); b=(fr>200)&(fr<4000); out.append(float((f[b]*fr[b]).sum()/(f[b].sum()+1e-6)))
    return np.clip((np.array(out)-600)/1300,0,1).round(2).tolist()
def sfx(n):
    t=lambda s:np.arange(int(SR*s))/SR
    if n=='cash':
        x=np.zeros(int(SR*.7)); 
        for at,f in((0,2100),(.07,2800),(.14,3500)): q=t(.5); i=int(at*SR); x[i:i+len(q)]+=np.sin(2*np.pi*f*q)*np.exp(-q*11)
        return (x/abs(x).max()*.6).astype(np.float32)
    if n=='sting':
        x=np.zeros(int(SR*1.3))
        for at,fs in((0,(147,175,208)),(.2,(110,131,156))):
            q=t(1.0); i=int(at*SR); 
            for f in fs: x[i:i+len(q)]+=(np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)+.25*np.sin(6*np.pi*f*q))*np.exp(-q*4)
        return (x/abs(x).max()*.8).astype(np.float32)
    return audio.sfx(n)
def music(total,bpm,seed):
    """Original light pizzicato bed (plucked strings by formula: no copyright)."""
    rng=np.random.default_rng(seed); out=np.zeros(int((total+2)*SR),np.float32); beat=60/bpm; cache={}
    def pluck(f,dur=.5,damp=.992):
        if f in cache: return cache[f]
        n=int(SR/f); b=rng.uniform(-1,1,n); b=np.convolve(np.r_[b,b,b],np.ones(5)/5,'same')[n:2*n]; N=int(SR*dur); y=np.empty(N)
        k=0
        while k<N: m=min(n,N-k); y[k:k+m]=b[:m]; k+=m; b=damp*.5*(b+np.roll(b,1))
        cache[f]=(y*np.linspace(1,0,N)).astype(np.float32); return cache[f]
    root=[196,220,174.6,207.7][seed%4]; ch=[(0,4,7),(9,12,16),(5,9,12),(7,11,14)]; i=0; tt=0.
    while tt<total:
        c=ch[(i//8)%4]; notes=[(root/2*2**(c[0]/12),.9)] if i%4==0 else [(root*2**(c[1+(i%3)%2]/12)*(2 if rng.random()<.25 else 1),.5)] if rng.random()<.78 else []
        for f,v in notes: p=pluck(round(f,2)); a=int(tt*SR); out[a:a+len(p)]+=p*v
        tt+=beat/2; i+=1
    return out[:int(total*SR)]*.5
def timeline(s,d,greg,silent=False):
    lines=[];parts=[];fx=[];ev=[];caps=[];t=.1;shots=[]
    for li,l in enumerate(s['lines']):
        take=d/'takes'/f"{l['who']}_ai_{key(l,greg)}.wav"; config.CLONE_SPEED=ACT[l['who']][2]*l.get('speed',1)
        if silent: q=max(.7,len(l['text'].split())/2.7); x=np.zeros(int(q*SR),np.float32); words=audio.estimate_words(l['text'],.05,q-.05)
        else: cl=audio.clean(take,d/'audio'); x=audio.read_pcm(cl); words=audio.word_times(cl,l['text'],len(x)/SR)
        t+=l.get('gap',.12) if li else 0
        dur=len(x)/SR; q={k:v for k,v in l.items() if k not in('ev','gap')}; q.update(t0=round(t,3),t1=round(t+dur,3),env=[round(abs(float(np.sin(k*.95)))*.9,2) for k in range(int(dur*FPS))] if silent else [round(v,2) for v in audio.envelope(x,FPS)],wide=wide(x)); lines.append(q); parts.append((t,x))
        shots.append(t-.06 if not lines[:-1] or l.get('shot')!=s['lines'][li-1].get('shot') or l['who']!=s['lines'][li-1]['who'] else shots[-1])
        if li and shots[-1]==t-.06 and not l.get('shot','all').startswith('all'): fx.append((t-.1,'whoosh',.16))
        if l.get('enter'): next(c for c in s['cast'] if c['id']==l['who'])['enter']=round(t-.25,3); fx.append((t-.28,'whoosh',.5))
        for e in l.get('ev',[]):
            at=0 if e['type']=='hook' and li==0 else t+e.get('at',0)*dur; ev.append({**e,**({'d':round(min(e.get('d',2),max(t+dur-at+.12,1.5 if e['type'] in('num','stamp') and li<len(s['lines'])-1 else 0)),3)} if e['type'] in('list','num','stamp') or (e['type']=='hook' and li) else {}),'t':round(at,3),'id':f'{li}_{len(ev)}'})
            if e.get('sfx'):
                for r in range(len(e.get('rows',[0]))): fx.append((at+(e.get('step',.6)*r+.25 if 'rows' in e else 0),e['sfx'],.5))
        g=[]
        def flush():
            if g: caps.append(dict(who=l['who'],t0=round(t+g[0][0],3),words=[[round(t+a,3),round(t+b,3),w] for a,b,w in g])); g.clear()
        for a,b,w in words:
            if g and (len(g)>=4 or sum(len(z[2])+1 for z in g)+len(w)>17): flush()
            g.append((a,b,w))
            if w[-1] in '.!?,:': flush()
        flush(); t+=dur
    total=t+.55
    for i,c in enumerate(caps): c['t1']=round(min(caps[i+1]['t0']-.04 if i+1<len(caps) else total,c['words'][-1][1]+.5),3)
    n=int(total*FPS); total=n/FPS; buf=np.zeros(int(total*SR)+SR*2,np.float32)
    for a,x in parts: i=int(a*SR); buf[i:i+len(x)]+=x
    duck=np.convolve(np.abs(buf[::441]),np.ones(30)/30,'same'); duck=np.repeat(np.clip(1-duck*5,.42,1),441)[:len(buf)]
    mu=music(total,s.get('tempo',100),sum(map(ord,s['slug']))); buf[:len(mu)]+=mu*duck[:len(mu)]*.13
    for a,nm,v in fx: x=sfx(nm); i=max(0,int(a*SR)); x=x[:len(buf)-i]; buf[i:i+len(x)]+=x*v*.5
    (d/'build').mkdir(exist_ok=True); raw=d/'build'/'_raw.wav'; audio.write_wav(raw,buf[:int(total*SR)]/max(1,abs(buf).max()/.97)); wav=d/'build'/'voice.wav'
    audio.run_ffmpeg(['-i',str(raw),'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000',str(wav)]); raw.unlink()
    return dict(fps=FPS,n=n,set=s['set'],setOpt=s.get('setOpt',{}),extra=s.get('extra',{}),cast=s['cast'],lines=lines,events=ev,caps=caps,shotStart=shots),wav
def info(s,d):
    tags=' '.join('#'+t for t in s['tags'][:3]); (d/'build'/'upload_info.txt').write_text(f"TITLE\n{s['title']}\n\nDESCRIPTION\n{s['desc']}\n\n{tags}\n\nHASHTAGS\n{' '.join('#'+t for t in s['tags'])}\n",encoding='utf-8')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('ids',nargs='+'); ap.add_argument('--voices',action='store_true'); ap.add_argument('--stills',action='store_true'); ap.add_argument('--greg',default='ai',choices=['ai','me']); ap.add_argument('--silent',action='store_true'); ap.add_argument('--out',default='short.mp4'); a=ap.parse_args()
    import render
    for i in a.ids:
        s=json.loads((V2/'scripts'/f'{i}.json').read_text(encoding='utf-8')); d=V2/'videos'/s['slug']; d.mkdir(parents=True,exist_ok=True); a.silent or voices(s,d,a.greg)
        if a.voices: continue
        job,wav=timeline(s,d,a.greg,a.silent); info(s,d); (d/'build'/'timeline.json').write_text(json.dumps(job)); print(i,'length %.1fs'%(job['n']/FPS),flush=True)
        if a.stills:
            fr=[2]+[int((l['t0']+(l['t1']-l['t0'])*.6)*FPS) for l in job['lines']]+[job['n']-4]; fs=render.stills(job,fr,V2/'lab'/i,'s'); 
            for f in fs[len(set(fr)):]: f.unlink()
            lst=sorted((V2/'lab'/i).glob('s_*.jpg')); keep={f'{x:04}' for x in fr}; [f.unlink() for f in lst if f.stem[2:] not in keep]
            from PIL import Image
            ims=[Image.open(f).resize((360,640)) for f in sorted((V2/'lab'/i).glob('s_*.jpg'))]; w=7; sh=Image.new('RGB',(360*w,640*-(-len(ims)//w)))
            [sh.paste(im,(360*(k%w),640*(k//w))) for k,im in enumerate(ims)]; sh.save(V2/'lab'/f'sheet_{i}.jpg',quality=88)
        else: render.video(job,wav,d/'build'/a.out); print(i,'done ->',d/'build'/a.out,flush=True)
if __name__=='__main__': main()
