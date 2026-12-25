"""render.py - draws a timeline with headless Chrome (own temporary profile) and pipes frames to ffmpeg."""
import json, os, sys, subprocess, tempfile, threading, shutil, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
V2=Path(__file__).resolve().parent; ROOT=V2.parent
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from engine import tools
def chrome():
    for p in [os.getenv('CHROME_PATH','').strip().strip('"'), r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', *map(shutil.which,('google-chrome','chromium','chromium-browser'))]:
        if p and Path(p).exists(): return str(p)
    raise SystemExit('Google Chrome was not found. Install it, or set CHROME_PATH in .env.')
def run(job, on_frame, timeout=900):
    done=threading.Event(); err=[]; lock=threading.Condition(); nxt=[0]; order=job.get('only') or list(range(job.get('n',1)))
    pos={f:i for i,f in enumerate(order)}
    class S(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        def log_message(self,*a): pass
        def _ok(self,b=b'',t='text/plain'):
            self.send_response(200); self.send_header('Content-Type',t); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            p=urlparse(self.path).path
            if p=='/job': return self._ok(json.dumps(job).encode(),'application/json')
            f=(V2/p[1:] if p.startswith('/stage/') else ROOT/p[1:] if p.startswith('/fonts/') else V2/'stage'/'index.html').resolve()
            if ROOT not in f.parents or not f.is_file(): self.send_response(404); self.send_header('Content-Length','0'); self.end_headers(); return
            self._ok(f.read_bytes(),{'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf'}.get(f.suffix,'application/octet-stream'))
        def do_POST(self):
            u=urlparse(self.path); b=self.rfile.read(int(self.headers.get('Content-Length',0)))
            if u.path=='/f':
                i=pos[int(parse_qs(u.query)['i'][0])]
                with lock:
                    lock.wait_for(lambda: nxt[0]==i,60); on_frame(order[i],b); nxt[0]+=1; lock.notify_all()
            elif u.path=='/err': err.append(b.decode()); done.set()
            else: done.set()
            self._ok()
    srv=ThreadingHTTPServer(('127.0.0.1',0),S); srv.daemon_threads=True; srv.handle_error=lambda *a: None; threading.Thread(target=srv.serve_forever,daemon=True).start()
    prof=tempfile.mkdtemp(prefix='pmle_')
    pr=subprocess.Popen([chrome(),'--headless=new',f'--user-data-dir={prof}','--no-first-run','--disable-extensions','--disable-background-timer-throttling','--disable-renderer-backgrounding',f'http://127.0.0.1:{srv.server_port}/'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ok=done.wait(timeout); pr.terminate()
    try: pr.wait(10)
    except Exception: pr.kill()
    srv.shutdown(); time.sleep(.3); shutil.rmtree(prof,ignore_errors=True)
    if err: raise RuntimeError(err[0])
    if not ok: raise RuntimeError('render timed out')
def video(job, wav, out):
    ff=subprocess.Popen([tools.ffmpeg(),'-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r',str(job['fps']),'-i','-','-i',str(wav),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-shortest',str(out)],stdin=subprocess.PIPE)
    run(job,lambda i,b: ff.stdin.write(b)); ff.stdin.close()
    if ff.wait(): raise RuntimeError('ffmpeg failed')
def stills(job, frames, outdir, name):
    outdir=Path(outdir); outdir.mkdir(exist_ok=True,parents=True); job={**job,'only':sorted(set(frames))}; r=[]
    run(job,lambda i,b:(outdir/f'{name}_{i:04}.jpg').write_bytes(b) or r.append(outdir/f'{name}_{i:04}.jpg')); return r
if __name__=='__main__':
    S=[]; ids='greg nina mom dad nana dave boss vic rent kid ricky kyle agent uncle cashier judge tax oldgreg wallet piggy card phone tablet loan bed tread knee back stomach chicken'.split()
    moods=['smug','happy','annoyed','normal','angry','plead']; dos=['shrug','hips','palm','wave','crossed','point']
    for i,a in enumerate(ids): S.append(dict(id=a,mood=moods[i%6],do=dos[(i*5)%6],x=300+(i%9)*540,y=1240+(i//9)*1230 if i<18 else 3080+((i-18)//9)*640,s=.95,open=.6 if i%3==0 else 0,wide=.6))
    run(dict(sheet=S,w=4960,h=3800,n=1),lambda i,b:(V2/'lab'/'cast.png').write_bytes(b)); print('cast sheet ok')
