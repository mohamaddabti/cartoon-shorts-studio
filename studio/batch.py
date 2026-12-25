"""batch.py [workers] - renders every script whose voices are recorded and whose video is missing; makes the thumbnail and runs check.py. Waits for voices until all are done."""
import sys,json,subprocess,time,os; os.environ["CUDA_VISIBLE_DEVICES"]="-1"
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
V2=Path(__file__).resolve().parent; ROOT=V2.parent; sys.path[:0]=[str(ROOT),str(V2)]
import build
from engine import tools
W=int(sys.argv[1]) if len(sys.argv)>1 else 2; only=sys.argv[2:]
ids=[p.stem for p in sorted((V2/'scripts').glob('*.json')) if (not only or p.stem in only)]
S={i:json.loads((V2/'scripts'/f'{i}.json').read_text(encoding='utf8')) for i in ids}
ready=lambda i:all((V2/'videos'/S[i]['slug']/'takes'/f"{l['who']}_ai_{build.key(l,'ai')}.wav").exists() for l in S[i]['lines'])
def go(i):
    t=time.time(); b=V2/'videos'/S[i]['slug']/'build'
    r=subprocess.run([sys.executable,str(V2/'build.py'),i],capture_output=True,text=True,errors='replace')
    if r.returncode or not (b/'short.mp4').exists(): print(i,'FAILED',r.stderr[-900:],flush=True); return
    subprocess.run([tools.ffmpeg(),'-y','-v','error','-ss','0.6','-i',str(b/'short.mp4'),'-frames:v','1','-q:v','2',str(b/'thumbnail.jpg')])
    c=subprocess.run([sys.executable,str(V2/'check.py'),i],capture_output=True,text=True,errors='replace',encoding='utf8'); (V2/'lab'/f'check_{i}.txt').write_text(c.stdout+(c.stderr[-600:] if c.returncode else ''),encoding='utf8'); print(i,'done %.0fs'%(time.time()-t),c.stdout.replace('\n',' | '),flush=True)
todo=[i for i in ids if only or not (V2/'videos'/S[i]['slug']/'build'/'short.mp4').exists()]; end=time.time()+9000
while not only and not all(map(ready,ids)) and time.time()<end: time.sleep(10)
with ThreadPoolExecutor(W) as ex:
    while todo and time.time()<end:
        for i in [i for i in todo if ready(i)]: todo.remove(i); ex.submit(go,i)
        time.sleep(5)
print('left:',todo)
