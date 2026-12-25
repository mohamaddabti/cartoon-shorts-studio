"""Kokoro makes a clean 12 s reference for every character (only needed to design NEW voices; needs: pip install kokoro-onnx soundfile, and kokoro-v1.0.onnx + voices-v1.0.bin in studio/models)."""
import subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from engine import tools
D=Path(__file__).parent; k=Kokoro(str(D/'models/kokoro-v1.0.onnx'),str(D/'models/voices-v1.0.bin'))
# voice blend, speed, size(formant+pitch together: >1 smaller body), lang
V={'greg':({'am_michael':.7,'am_puck':.3},1.08,1.0,'en-us'),'nina':({'af_heart':1},1.05,1.0,'en-us'),'mom':({'af_kore':.6,'af_aoede':.4},1.08,.96,'en-us'),
'dad':({'am_onyx':1},.98,.97,'en-us'),'nana':({'bf_alice':.7,'bf_emma':.3},.9,.93,'en-us'),'dave':({'am_puck':.6,'am_liam':.4},1.15,1.06,'en-us'),
'boss':({'am_fenrir':1},1.05,.95,'en-us'),'vic':({'am_eric':.5,'am_adam':.5},1.0,.93,'en-us'),'wallet':({'am_santa':1},1.0,1.1,'en-us'),
'rent':({'bm_george':1},.98,.95,'en-gb'),'piggy':({'af_jessica':1},1.05,1.22,'en-us'),'card':({'bm_fable':.5,'am_echo':.5},.95,1.0,'en-gb'),
'phone':({'af_river':1},1.1,1.05,'en-us'),'kid':({'af_sky':.6,'af_jessica':.4},1.02,1.14,'en-us'),'ricky':({'am_adam':.5,'am_echo':.5},1.12,1.04,'en-us'),'kyle':({'am_liam':1},1.08,1.05,'en-us'),'agent':({'af_bella':1},1.08,1.0,'en-us'),'uncle':({'am_eric':1},.98,.92,'en-us'),'cashier':({'af_nova':1},1.06,1.03,'en-us'),'tax':({'bm_daniel':1},1.0,1.0,'en-gb'),'tablet':({'af_alloy':1},1.04,1.07,'en-us'),'loan':({'am_puck':1},1.08,.96,'en-us'),'bed':({'af_nicole':1},.98,.97,'en-us'),'tread':({'am_onyx':.5,'am_fenrir':.5},1.08,.92,'en-us'),'knee':({'am_echo':1},1.02,1.1,'en-us'),'back':({'bm_lewis':.5,'am_onyx':.5},.95,.9,'en-us'),'stomach':({'bf_lily':1},1.02,1.1,'en-gb'),'chicken':({'bm_fable':1},1.0,1.06,'en-gb'),
'judge':({'bm_lewis':1},.92,.93,'en-gb')}
T="Oh, hold on. Wait a second. You did what? No, no, I'm not upset. I just think it's interesting, that's all! Honestly, I had a whole plan for today, and this was not in the plan. Fine. Tell me everything, from the beginning."
for n,(mix,sp,size,lang) in V.items():
    if (D/'voices'/f'{n}.wav').exists(): continue
    st=sum(k.get_voice_style(v)*w for v,w in mix.items()).astype(np.float32)
    a,sr=k.create(T,voice=st,speed=sp,lang=lang); tmp=D/'lab'/f'k_{n}.wav'; sf.write(tmp,a,sr)
    af=f"asetrate={int(sr*size)},aresample={sr},atempo={1/size:.5f},loudnorm=I=-18:TP=-2" if size!=1 else "loudnorm=I=-18:TP=-2"
    subprocess.run([tools.ffmpeg(),'-y','-v','error','-i',str(tmp),'-af',af,'-ar','24000','-ac','1',str(D/'voices'/f'{n}.wav')],check=True); print(n,round(len(a)/sr,1),flush=True)
