"""check.py example ... - checks the finished mp4: size, length, loudness, dead air, spoken words vs script, and a frame sheet."""
import sys,json,re,subprocess
from pathlib import Path
V2=Path(__file__).resolve().parent; ROOT=V2.parent; sys.path[:0]=[str(ROOT),str(V2)]
from engine import audio, tools
import numscore
run=lambda a:subprocess.run(a,capture_output=True,text=True,errors='replace')
for i in sys.argv[1:]:
    s=json.loads((V2/'scripts'/f'{i}.json').read_text(encoding='utf8')); f=V2/'videos'/s['slug']/'build'/'short.mp4'
    p=run([tools.ffprobe(),'-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration','-of','csv=p=0',str(f)]).stdout.split()
    e=run([tools.ffmpeg(),'-hide_banner','-i',str(f),'-af','ebur128=peak=true,silencedetect=n=-38dB:d=0.7','-f','null','-']).stderr
    I=re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]; pk=re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1]; sil=re.findall(r'silence_duration: ([\d.]+)',e)
    j=json.loads((f.parent/'timeline.json').read_text()); x=audio.read_pcm(f); bad=[]
    for l in j['lines']:
        w=V2/'lab'/f'_c{i}.wav'; audio.write_wav(w,x[max(0,int((l['t0']-.08)*audio.SR)):int((l['t1']+.01)*audio.SR)]); h=' '.join(q for *_,q in (audio.transcribe_words(w,l['text']) or []))

        if numscore.score(h,l["text"]): bad.append(f'   script "{l["text"]}" / heard "{h}"')
    dur=j['n']/j['fps']; subprocess.run([tools.ffmpeg(),'-y','-v','error','-i',str(f),'-vf',f'fps=20/{dur},scale=250:-1,tile=10x2','-frames:v','1',str(V2/'lab'/f'final_{i}.jpg')])
    print(i,p,f'loudness {I} LUFS peak {pk}',f'silences {sil}',f'{len(j["lines"])-len(bad)}/{len(j["lines"])} lines exact',*bad,sep='\n  ',flush=True)
