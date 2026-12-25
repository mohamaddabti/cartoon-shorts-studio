// rig.js - the cast. Full bodies, 2-bone arms, hands, springy faces. Units: px, origin = between the feet.
const TAU=Math.PI*2, lerp=(a,b,k)=>a+(b-a)*k, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
function rgb(h){if(h.length==4)h='#'+[...h.slice(1)].map(q=>q+q).join('');const n=parseInt(h.slice(1),16);return[n>>16,n>>8&255,n&255]}
const cc={};function mix(a,b,k){const q=a+b+k;if(cc[q])return cc[q];const x=rgb(a),y=rgb(b);return cc[q]='#'+x.map((v,i)=>Math.round(lerp(v,y[i],k)).toString(16).padStart(2,'0')).join('')}
const dark=(c,k=.55)=>mix(c,'#1b1030',k), lite=(c,k=.25)=>mix(c,'#fff6e0',k);
const LW=7;
function paint(c,p,fill,o={}){c.fillStyle=fill;c.fill(p);if(o.shade!==0){c.save();c.clip(p);c.fillStyle=dark(fill,o.shade??.16);c.translate(o.sx??-34,o.sy??-20);const big=new Path2D();big.rect(-3000,-3000,6000,6000);big.addPath(p);c.fill(big,'evenodd');c.restore()}
 if(o.line!==0){c.lineWidth=o.line??LW;c.lineJoin='round';c.strokeStyle=o.stroke??dark(fill,.62);c.stroke(p)}}
function P(f){const p=new Path2D();f(p);return p}
const rr=(x,y,w,h,r)=>P(p=>p.roundRect(x,y,w,h,r)), el=(x,y,a,b,t=0)=>P(p=>p.ellipse(x,y,a,b,t,0,TAU));
function line(c,pts,w,col,out){c.lineCap='round';c.lineJoin='round';const p=P(p=>{p.moveTo(...pts[0]);if(pts.length==3)p.quadraticCurveTo(...pts[1],...pts[2]);else for(const q of pts.slice(1))p.lineTo(...q)});if(out!==0){c.lineWidth=w+LW*2;c.strokeStyle=out||dark(col,.62);c.stroke(p)}c.lineWidth=w;c.strokeStyle=col;c.stroke(p)}

const CAST={
 greg:{name:'GREG',tag:'#3f7ff0',skin:'#d99f6c',hair:'#33221c',top:'#3f7ff0',pants:'#39415f',shoe:'#f4f1ea',sh:150,waist:120,torso:310,leg:400,hw:118,hh:130,jaw:.86,style:'messy',brow:15,hood:1,stubble:1},
 nina:{name:'NINA',tag:'#f2a516',skin:'#b97a50',hair:'#2a1720',top:'#f4b02e',pants:'#6b3550',shoe:'#fff',sh:122,waist:92,torso:285,leg:410,hw:108,hh:124,jaw:.74,style:'wavy',brow:9,lash:1,ear:'#7ff0d8',lip:'#c2454f'},
 mom:{name:'MOM',tag:'#ec5c8d',skin:'#dfa577',hair:'#6d4632',top:'#ec6c97',pants:'#59508c',shoe:'#4b3b66',sh:142,waist:152,torso:285,leg:330,hw:120,hh:120,jaw:.92,style:'bun',brow:9,lash:1,cardi:'#fff1df',chain:1,lip:'#c8434f'},
 dad:{name:'DAD',tag:'#3f9d63',skin:'#d59a6b',hair:'#a9a6ad',top:'#4fa56e',pants:'#c3a578',shoe:'#fbfbfb',sh:158,waist:172,torso:335,leg:400,hw:114,hh:138,jaw:.95,style:'recede',brow:17,browc:'#77747c',glasses:'sq',stache:1,polo:1,belt:1},
 nana:{name:'NANA',tag:'#9b62e0',skin:'#e6b48c',hair:'#f3eff6',top:'#8d5bd6',pants:'#8d5bd6',shoe:'#5b4a7a',sh:120,waist:138,torso:265,leg:215,hw:116,hh:112,jaw:.95,style:'cloud',brow:8,browc:'#cfc8d6',glasses:'round',pearls:1,dress:1,wrinkle:1,lip:'#d1495b'},
 dave:{name:'DAVE',tag:'#ff7a2f',skin:'#8d5b3c',hair:'#1f1714',top:'#ff7a2f',pants:'#2f6f86',shoe:'#ffe14f',sh:138,waist:100,torso:320,leg:440,hw:104,hh:136,jaw:.8,style:'cap',cap:'#2fb8a6',brow:13,goatee:1,tee:1},
 boss:{name:'MR. MILLER',tag:'#e0453f',skin:'#f0c09a',hair:'#8d8a92',top:'#33406b',pants:'#2a3458',shoe:'#1d1a26',sh:188,waist:170,torso:345,leg:380,hw:128,hh:132,jaw:1.08,style:'side',brow:16,suit:'#e0453f'},
 vic:{name:'VIC',tag:'#a5673a',skin:'#e0a57c',hair:'#4a3027',top:'#8a5a38',pants:'#50525c',shoe:'#2c211c',sh:170,waist:178,torso:320,leg:350,hw:122,hh:126,jaw:1.02,style:'bald',brow:19,beard:1,keys:1},
 wallet:{name:'WALLET',tag:'#b0642f',obj:'wallet',skin:'#a8602f',brow:12,scale:1},
 piggy:{name:'PIGGY',tag:'#ff7fa5',obj:'piggy',skin:'#ff9dba',brow:8,scale:1},
 card:{name:'CARD',tag:'#6a5cff',obj:'card',skin:'#5b4df0',brow:12,scale:1},
 rent:{name:'RENT',tag:'#d8383f',skin:'#f3e2c0',hair:'#c5443f',top:'#3a2338',pants:'#2a1a2b',shoe:'#16101a',sh:200,waist:175,torso:360,leg:420,hw:150,hh:140,jaw:1.1,style:'house',brow:20,suit:'#e9b93a'},
 kid:{name:'LILY',tag:'#ff6fb0',skin:'#c98d62',hair:'#4a2a1c',top:'#ff9fcf',pants:'#5aa9e6',shoe:'#ffdf4f',sh:92,waist:88,torso:190,leg:190,hw:106,hh:104,jaw:.95,style:'pigs',brow:8,lash:1,tee:'★'},
 ricky:{name:'COUSIN RICKY',tag:'#a640d6',skin:'#c98a5a',hair:'#17110f',top:'#8d35b8',pants:'#f0ead8',shoe:'#b0422e',sh:150,waist:118,torso:310,leg:400,hw:112,hh:130,jaw:.86,style:'side',brow:15,goatee:1,chain:1},
 kyle:{name:'KYLE',tag:'#1fb5a6',skin:'#f1c6a2',hair:'#d9a648',top:'#25b3a6',pants:'#4a5572',shoe:'#fff',sh:136,waist:104,torso:305,leg:415,hw:106,hh:128,jaw:.8,style:'messy',brow:12,polo:1},
 agent:{name:'AGENT',tag:'#e8543f',skin:'#efc09b',hair:'#b5432a',top:'#d8433f',pants:'#3a3050',shoe:'#221a30',sh:124,waist:98,torso:290,leg:410,hw:108,hh:122,jaw:.76,style:'wavy',brow:9,lash:1,ear:'#ffd34d',lip:'#b3263a',cardi:'#fdfdff'},
 uncle:{name:'UNCLE BOB',tag:'#ef8b2c',skin:'#e2a578',hair:'#8f8b93',top:'#f0952f',pants:'#7a6a4f',shoe:'#fff',sh:172,waist:192,torso:325,leg:350,hw:124,hh:126,jaw:1.05,style:'recede',brow:18,browc:'#77747c',stache:1,polo:1,belt:1},
 cashier:{name:'CASHIER',tag:'#2fa866',skin:'#a86f48',hair:'#241712',top:'#2fa866',pants:'#33384f',shoe:'#fff',sh:124,waist:96,torso:295,leg:405,hw:106,hh:122,jaw:.78,style:'cap',cap:'#1f7a49',brow:10,lash:1,ear:'#ffd34d',lip:'#b8434f',tee:'HI!'},
 judge:{name:'JUDGE',tag:'#d9a42e',skin:'#e6b48c',hair:'#eceaf0',top:'#2a2735',pants:'#2a2735',shoe:'#16131f',sh:178,waist:170,torso:340,leg:380,hw:120,hh:128,jaw:1,style:'cloud',brow:18,browc:'#a7a3b0',suit:'#f4f1fa'},
 tax:{name:'TAX MAN',tag:'#35b877',skin:'#d9b08a',hair:'#3b3540',top:'#5f7380',pants:'#4b5b66',shoe:'#1f2228',sh:132,waist:108,torso:320,leg:430,hw:100,hh:140,jaw:.8,style:'side',brow:12,glasses:'sq',suit:'#3f9d63'},
 oldgreg:{name:'OLD GREG',tag:'#7fb0f0',skin:'#d29a6a',hair:'#eeeaf2',top:'#5f86b8',pants:'#6b6f7d',shoe:'#5b4a3a',sh:136,waist:140,torso:285,leg:360,hw:118,hh:130,jaw:.9,style:'messy',brow:16,browc:'#cfcbd6',glasses:'round',stache:1,wrinkle:1,cardi:'#fff1df'},
 phone:{name:'PHONE',tag:'#27b3d6',obj:'phone',skin:'#7fd8f5',brow:10},
 tablet:{name:'TIP SCREEN',tag:'#2fa8e0',obj:'tablet',skin:'#a9e3ff',brow:10},
 loan:{name:'STUDENT LOAN',tag:'#e0453f',obj:'loan',skin:'#fbeecb',brow:12},
 bed:{name:'BED',tag:'#7a8be8',obj:'bed',skin:'#fffaf2',brow:9},
 tread:{name:'TREADMILL',tag:'#ff5a3c',obj:'tread',skin:'#ffb199',brow:16},
 knee:{name:'LEFT KNEE',tag:'#e58a5a',obj:'knee',skin:'#e0a377',brow:13},
 back:{name:'BACK',tag:'#d06a4a',obj:'back',skin:'#d99467',brow:17},
 stomach:{name:'STOMACH',tag:'#f0709a',obj:'stomach',skin:'#f79ab5',brow:9},
 chicken:{name:'MEAL PREP',tag:'#e39a3a',obj:'chicken',skin:'#e9b163',brow:11},
};
// mood: brow height, brow tilt (+ = angry), upper lid, lower lid, pupil size, mouth curve, eye size
const MOOD={normal:[0,0,.12,0,1,.25,1],happy:[-8,-.05,.05,.35,1,1,1],smug:[-2,.1,.42,.18,1,.7,1],angry:[12,.42,.24,.12,.85,-.8,1],annoyed:[8,.14,.45,.1,.95,-.35,1],sad:[-4,-.38,.3,0,1.1,-.8,1],
 shocked:[-26,-.08,-.1,0,.55,-.2,1.24],nervous:[-14,-.3,0,.06,.72,-.3,1.08],dead:[2,0,.55,0,.9,-.08,1],plead:[-16,-.42,0,.05,1.4,-.35,1.12],sus:[4,.2,.5,.3,.9,-.15,1]};
// gestures: [Lx,Ly,Lhand, Rx,Ry,Rhand]  relative to each shoulder; x is outward, y down. body facing viewer
const DO={idle:[22,250,'rest',22,250,'rest'],shrug:[135,60,'open',135,60,'open'],hips:[36,205,'fist',36,205,'fist'],crossed:[-150,120,'fist',-150,150,'fist'],
 point:[22,250,'rest',215,-10,'point'],pointup:[22,250,'rest',90,-165,'point'],self:[22,250,'rest',-90,95,'open'],palm:[22,245,'rest',170,70,'palm'],palms:[150,40,'palm',150,40,'palm'],
 facepalm:[22,250,'rest',-88,-150,'open'],chin:[-120,140,'fist',-92,-62,'fist'],plead:[-108,50,'fist',-108,50,'fist'],up:[120,-190,'open',120,-190,'open'],stop:[22,250,'rest',140,-70,'open'],
 heart:[22,250,'rest',-112,70,'open'],hold:[22,250,'rest',60,70,'hold'],holdboth:[-40,110,'hold',-40,110,'hold'],lean:[40,200,'fist',190,40,'fist'],wave:[22,250,'rest',120,-170,'open'],count:[-60,60,'open',-30,20,'point'],throw:[60,190,'fist',215,-120,'open']};
class Spring{constructor(v){this.v=v;this.d=0}to(t,k=190,z=17){const dt=1/60;for(let i=0;i<2;i++){this.d+=((t-this.v)*k-this.d*z)*dt;this.v+=this.d*dt}return this.v}}
class Actor{
 constructor(id,seed=1){this.id=id;this.k=CAST[id];this.s={};this.seed=seed*7.3;this.mood='normal';this.do='idle';this.look=[0,0];this.turn=0;this.open=0;this.wide=.5;this.prop=null;this.hands=['rest','rest'];this.pop=0;this.talk=0}
 sp(n,t,k,z){return(this.s[n]??=new Spring(t)).to(t,k,z)}
 kick(v=1){this.sp('sq',0);this.s.sq.d+=v*2.4}
 draw(c,t){const A=this,k=A.k,m=MOOD[A.mood]||MOOD.normal,dn=k.obj?({chin:'hips',self:'palms',heart:'palms',count:'pointup'}[A.do]||A.do):A.do,g0=DO[dn]||DO.idle,g=A.flip?[...g0.slice(3),...g0.slice(0,3)]:g0,ai=A.flip?0:1;const f={};['by','bt','lu','ll','pu','cu','es'].forEach((n,i)=>f[n]=A.sp(n,m[i],260,20));
  const lx=A.sp('lx',A.look[0],300,26),ly=A.sp('ly',A.look[1],300,26),turn=A.sp('tn',A.turn,150,17),open=A.sp('op',A.open,900,46),wide=A.sp('wd',A.wide,500,36);
  const sq=A.sp('sq',0,240,11),bob=Math.sin(t*2.1+A.seed)*3+A.talk*Math.sin(t*9+A.seed)*4,tilt=A.sp('ti',(A.tilt||0)+A.talk*Math.sin(t*3.3+A.seed)*.045,120,13),lean=A.sp('le',A.lean||0,120,14);
  const hd=A.hop?-Math.abs(Math.sin(t*11))*26:0;const blink=((t+A.seed)%3.4)<.12?1:0;
  c.save();c.translate(0,hd);c.scale(1-sq*.5,1+sq*.5);
  const F={...f,lx,ly,turn,open,wide,bob,tilt,lean,blink,t};
  const wob=A.talk*Math.sin(t*6.2+A.seed)*9;const arm=['L','R'].map((s,i)=>[A.sp('ax'+s,g[i*3],130,14)+wob*(i?1:-.6),A.sp('ay'+s,g[i*3+1],130,14)+Math.abs(wob)*.8+(A.do=='wave'&&i==ai?Math.sin(t*14)*20:0),g[i*3+2]]);
  c.save();c.globalAlpha=A.flat?0:.22;c.fillStyle='#1b1030';c.beginPath();c.ellipse(0,4-hd,170,24,0,0,TAU);c.fill();c.restore();
  if(k.obj)A.object(c,F,arm);else A.human(c,F,arm);c.restore()}
 hand(c,x,y,a,type,side,col){c.save();c.translate(x,y);c.rotate(a);c.scale(side,1);const F=(pts,w=17)=>line(c,pts,w,col);
  if(type=='open'){F([[2,-6],[-30,-22],[-34,-34]]);F([[-8,-16],[-14,-44]].map(v=>v));F([[4,-18],[4,-52]]);F([[16,-14],[22,-44]])}
  else if(type=='palm'){F([[0,0],[26,-12],[44,-8]]);F([[0,8],[34,4],[50,8]]);F([[-4,-6],[-6,-34]])}
  else if(type=='point'){F([[4,-10],[6,-62]],18);F([[-8,-4],[-26,-16]],16)}
  paint(c,el(0,0,type=='rest'?24:27,type=='rest'?29:27),col,{shade:.1,sx:-8,sy:-6});
  if(type=='fist'||type=='hold'||type=='point'){c.strokeStyle=dark(col,.45);c.lineWidth=4;c.beginPath();for(const q of[-9,1,11]){c.moveTo(q,-16);c.lineTo(q+1,-3)}c.stroke()}c.restore()}
 arm(c,sx,sy,tx,ty,side,type,colS,colF,w,L=152){let dx=tx-sx,dy=ty-sy,d=Math.hypot(dx,dy),M=L*2-4;if(d>M){tx=sx+dx*M/d;ty=sy+dy*M/d;dx=tx-sx;dy=ty-sy;d=M}
  const h=Math.sqrt(Math.max(0,L*L-d*d/4)),nx=-dy/d,ny=dx/d;let e1=[sx+dx/2+nx*h,sy+dy/2+ny*h],e2=[sx+dx/2-nx*h,sy+dy/2-ny*h];const sc=e=>e[0]*side*.45+e[1];const e=sc(e1)>sc(e2)?e1:e2;
  const ang=Math.atan2(ty-e[1],tx-e[0])+Math.PI/2;
  line(c,[[lerp(e[0],tx,.55),lerp(e[1],ty,.55)],[tx,ty]],w*.62,this.k.obj?colF:this.k.skin);this.hand(c,tx,ty,type=='rest'?0:ang,type,side,this.k.obj?colF:this.k.skin);
  line(c,[[sx,sy],[e[0]+(e[0]-(sx+tx)/2)*.25,e[1]+(e[1]-(sy+ty)/2)*.25],[lerp(e[0],tx,.7),lerp(e[1],ty,.7)]],w,colS);
  if(this.prop&&this.propSide===side){c.save();c.translate(tx,ty-10);c.rotate((this.propRot||0));PROPS[this.prop](c,this);c.restore();if(type=='hold')this.hand(c,tx,ty+6,0,'fist',side,this.k.obj?colF:this.k.skin)}}
 human(c,F,arm){const k=this.k,hip=-k.leg,sy=hip-k.torso,tb=F.bob*.5;const col=k.top;
  // legs
  if(k.dress){for(const s of[-1,1]){line(c,[[s*48,hip+40],[s*50,-26]],34,k.skin);paint(c,P(p=>{p.roundRect(s*50-36+s*10,-40,72,42,20)}),k.shoe)}}
  else for(const s of[-1,1]){const lg=P(p=>{p.moveTo(s*4,hip-10);p.lineTo(s*(k.waist*.98),hip-10);p.quadraticCurveTo(s*(k.waist*.95),hip*.5,s*(k.waist*.62+14),-30);p.lineTo(s*(k.waist*.62-46),-30);p.quadraticCurveTo(s*20,hip*.5,s*4,hip+70);p.closePath()});paint(c,lg,k.pants);paint(c,P(p=>{const x=s*(k.waist*.62-14);p.moveTo(x-44+s*12,0);p.quadraticCurveTo(x-48+s*12,-46,x+s*6,-46);p.quadraticCurveTo(x+48+s*12,-44,x+46+s*14,0);p.closePath()}),k.shoe)}
  c.save();c.translate(0,hip);c.rotate(F.lean);c.translate(0,-hip);
  const hx=F.lean*60+F.turn*10,hy=sy-k.hh-34+F.bob;
  if(k.style=='wavy'){c.save();c.translate(hx,hy);c.rotate(F.tilt*.6);const sw=Math.sin(F.t*2)*4;paint(c,P(p=>{p.moveTo(-k.hw-18,-50);p.bezierCurveTo(-k.hw-70,80,-k.hw-10+sw,150,-k.hw-46+sw,270);p.bezierCurveTo(-60,320,60,320,k.hw+40+sw,264);p.bezierCurveTo(k.hw+10+sw,150,k.hw+66,70,k.hw+16,-50);p.closePath()}),k.hair);c.restore()}
  const T=P(p=>{const w=k.sh,b=k.waist,y0=sy+tb;p.moveTo(-50,y0-6);p.bezierCurveTo(-w*.8,y0,-w,y0+18,-w,y0+80);p.bezierCurveTo(-w*.92,y0+k.torso*.5,-b,hip-90,-b-(k.dress?30:4),hip+(k.dress?110:16));p.quadraticCurveTo(0,hip+(k.dress?134:34),b+(k.dress?30:4),hip+(k.dress?110:16));p.bezierCurveTo(b,hip-90,w*.92,y0+k.torso*.5,w,y0+80);p.bezierCurveTo(w,y0+18,w*.8,y0,50,y0-6);p.closePath()});
  const back=[],front=[];[-1,1].forEach((s,i)=>{const a=arm[i],o=[c,s*(k.sh-26),sy+62+tb,s*(k.sh-26)+s*a[0],sy+62+tb+a[1],s,a[2],k.tee||k.polo||k.dress?col:col,col,k.sh>165?66:56,k.dress?128:152];((a[2]=='rest')?back:front).push(o)});
  back.forEach(o=>this.arm(...o));paint(c,T,col,{sx:-44,sy:-10});
  c.save();c.clip(T);const y0=sy+tb;
  if(k.dress){for(let i=0;i<34;i++){const x=(i%6)*58-150+((i/6)|0)%2*28,y=y0+40+((i/6)|0)*58;c.fillStyle=i%2?'#ffd9f0':'#ffe07a';for(let q=0;q<5;q++){c.beginPath();c.arc(x+Math.cos(q*TAU/5)*7,y+Math.sin(q*TAU/5)*7,5,0,TAU);c.fill()}}}
  if(k.cardi){paint(c,P(p=>{p.moveTo(-46,y0-20);p.quadraticCurveTo(-20,y0+180,-34,hip+60);p.lineTo(34,hip+60);p.quadraticCurveTo(20,y0+180,46,y0-20);p.closePath()}),k.cardi,{shade:.06});for(let i=0;i<4;i++)paint(c,el(-48,y0+110+i*48,7,7),'#fff',{line:4,shade:0})}
  if(k.suit){paint(c,P(p=>{p.moveTo(-64,y0-20);p.lineTo(0,y0+190);p.lineTo(64,y0-20);p.closePath()}),'#fdfdff',{shade:.08});paint(c,P(p=>{p.moveTo(-18,y0+16);p.lineTo(18,y0+16);p.lineTo(12,y0+40);p.lineTo(30,y0+180);p.lineTo(0,y0+220);p.lineTo(-30,y0+180);p.lineTo(-12,y0+40);p.closePath()}),k.suit,{sx:-10,sy:0});for(const s of[-1,1])paint(c,P(p=>{p.moveTo(s*62,y0-16);p.lineTo(s*110,y0+70);p.lineTo(s*78,y0+92);p.lineTo(s*4,y0+214);p.closePath()}),lite(col,.1),{shade:0})}
  if(k.polo){paint(c,rr(-16,y0,32,110,8),lite(col,.14),{shade:0,line:5});for(const q of[44,82])paint(c,el(0,y0+q,5,5),'#fff',{shade:0,line:3})}
  if(k.belt){paint(c,rr(-240,hip-22,480,34,4),'#5b3a26');paint(c,rr(-26,hip-26,52,42,8),'#e9c04a',{shade:0})}
  if(k.tee){c.fillStyle=lite(col,.6);c.font='900 74px Poppins';c.textAlign='center';c.fillText(k.tee===1?'BRO':k.tee,0,y0+k.torso*.6)}
  if(k.hood){paint(c,P(p=>{p.moveTo(-86,hip-20);p.lineTo(-62,hip-110);p.lineTo(62,hip-110);p.lineTo(86,hip-20);p.closePath()}),dark(col,.12),{shade:0,line:5})}
  if(k.keys){for(let i=0;i<3;i++)paint(c,rr(70+i*14,hip-20+i*6,10,54,4),'#e9c04a',{shade:0,line:4})}
  c.restore();
  // neck
  paint(c,rr(-34+hx*.4,sy-56+F.bob*.8,68,78,26),dark(k.skin,.12),{shade:0});
  if(k.hood){paint(c,P(p=>{p.moveTo(-96,y0+34);p.quadraticCurveTo(-104,y0-34,-40,y0-30);p.quadraticCurveTo(0,y0+30,40,y0-30);p.quadraticCurveTo(104,y0-34,96,y0+34);p.quadraticCurveTo(0,y0+84,-96,y0+34);p.closePath()}),lite(col,.12),{shade:.1});for(const s of[-1,1])line(c,[[s*24,y0+50],[s*(26+Math.sin(F.t*3)*2),y0+132]],8,'#f6f3ee')}
  if(k.polo)for(const s of[-1,1])paint(c,P(p=>{p.moveTo(0,y0+12);p.lineTo(s*58,y0-24);p.lineTo(s*70,y0+26);p.lineTo(s*26,y0+44);p.closePath()}),lite(col,.14),{shade:0});
  if(k.pearls)for(let i=-4;i<=4;i++)paint(c,el(i*15,y0+30-i*i*2,10,10),'#fffaf0',{shade:.1,line:4,sx:-4,sy:-4});
  c.save();c.translate(hx,hy);c.translate(0,k.hh*.8);c.rotate(F.tilt);c.translate(0,-k.hh*.8);this.head(c,F);c.restore();
  if(k.chain){c.strokeStyle='#e9c04a';c.lineWidth=5;c.beginPath();c.moveTo(-60,y0-6);c.quadraticCurveTo(0,y0+90,60,y0-6);c.stroke()}
  front.forEach(o=>this.arm(...o));c.restore()}
 head(c,F){const k=this.k,w=k.hw,h=k.hh,j=k.jaw,tx=F.turn*24;
  if(k.style=='bun')paint(c,el(0-tx*.5,-h-34,58,50),k.hair);
  if(k.style=='pigs')for(const s of[-1,1]){const sw=Math.sin(F.t*3+s)*6;paint(c,el(s*(w+34)-tx*.4+sw,16,36,62,-s*.25),k.hair);paint(c,el(s*(w+10)-tx*.4,-30,15,15),'#ffdf4f',{line:4,shade:0})}
  if(k.style=='cloud'){const p=new Path2D();for(let i=0;i<15;i++){const a=Math.PI*.86+i*Math.PI*1.28/14;p.moveTo(0,0);p.addPath(el(Math.cos(a)*(w+14)-tx*.3,Math.sin(a)*(h+4)-8,46,44))}c.lineWidth=LW*2;c.strokeStyle=dark(k.hair,.5);c.stroke(p);c.fillStyle=k.hair;c.fill(p)}
  for(const s of[-1,1]){const ex=s*(w-2)-tx*.6;paint(c,el(ex,14,22,31),k.skin,{shade:.08});c.strokeStyle=dark(k.skin,.4);c.lineWidth=5;c.beginPath();c.arc(ex+s*2,14,11,s>0?-1.4:1.7,s>0?1.4:4.6);c.stroke();if(k.ear)paint(c,el(ex,58,12,15),k.ear,{shade:.1,line:4})}
  const H=k.style=='house'?P(p=>{p.roundRect(-w,-h*.75,w*2,h*1.7,26)}):P(p=>{p.moveTo(0,-h);p.bezierCurveTo(w*.72,-h,w,-h*.55,w,-h*.02);p.bezierCurveTo(w,h*.42,w*j*.82,h*.98,w*.18*j,h);p.quadraticCurveTo(0,h*1.03,-w*.18*j,h);p.bezierCurveTo(-w*j*.82,h*.98,-w,h*.42,-w,-h*.02);p.bezierCurveTo(-w,-h*.55,-w*.72,-h,0,-h);p.closePath()});
  paint(c,H,k.skin,{sx:-26,sy:-16,shade:.12});
  c.save();c.clip(H);
  if(k.stubble){c.globalAlpha=.16;c.fillStyle=k.hair;c.beginPath();c.ellipse(tx,h*.86,w*.8,h*.5,0,0,TAU);c.fill();c.globalAlpha=1}
  if(k.beard){c.fillStyle=k.hair;const b=P(p=>{p.moveTo(-w-20,-6);p.quadraticCurveTo(-w*.62+tx,h*.3,-w*.44+tx,h*.3);p.quadraticCurveTo(tx,h*.12,w*.44+tx,h*.3);p.quadraticCurveTo(w*.62+tx,h*.3,w+20,-6);p.lineTo(w+20,h+30);p.lineTo(-w-20,h+30);p.closePath()});paint(c,b,k.hair,{line:5})}
  if(k.goatee)paint(c,el(tx,h*.93,30,24),k.hair,{line:0,shade:0});
  if(k.wrinkle){c.strokeStyle=dark(k.skin,.3);c.lineWidth=4;for(const s of[-1,1]){c.beginPath();c.arc(tx+s*92,30,16,s>0?2.4:-.6,s>0?3.9:.8);c.stroke()}for(const q of[0,14]){c.beginPath();c.moveTo(tx-34,-h*.66+q);c.quadraticCurveTo(tx,-h*.7+q,tx+34,-h*.66+q);c.stroke()}}
  c.globalAlpha=.32;c.fillStyle='#ff6b5e';for(const s of[-1,1]){c.beginPath();c.ellipse(tx+s*w*.62,h*.36,24,15,0,0,TAU);c.fill()}c.globalAlpha=1;c.restore();
  if(k.style=='house'){for(const s of[-1,1])paint(c,rr(s*(w-34)-24,-h*.62,48,44,6),'#ffd873',{shade:0});paint(c,P(p=>{p.moveTo(-w-44,-h*.66);p.lineTo(0,-h*1.62);p.lineTo(w+44,-h*.66);p.closePath()}),k.hair);paint(c,rr(w*.42,-h*1.6,42,66,4),'#8a4a3e')}
  this.face(c,F,tx,k.style=='house'?10:0,w/118);this.hairFront(c,F,tx);c.save();c.translate(tx,k.style=='house'?10:0);c.scale(w/118,w/118);this.brows(c,F);c.restore()}
 hairFront(c,F,tx){const k=this.k,w=k.hw,h=k.hh,hc=k.hair;const s=k.style;const q=tx*.35;
  if(s=='messy')paint(c,P(p=>{p.moveTo(-w-6,-8);p.bezierCurveTo(-w-22,-h*.9,-w*.5,-h-46,-20,-h-32);p.lineTo(6,-h-62);p.lineTo(26,-h-34);p.lineTo(62,-h-50);p.lineTo(66,-h-22);p.bezierCurveTo(w*.9,-h,w+18,-h*.6,w+6,-8);p.quadraticCurveTo(w-6,-46,w-22,-62);p.lineTo(w*.5+q,-h*.5);p.lineTo(w*.32+q,-h*.68);p.lineTo(2+q,-h*.46);p.lineTo(-14+q,-h*.66);p.lineTo(-w*.55+q,-h*.44);p.quadraticCurveTo(-w+8,-46,-w-6,-8);p.closePath()}),hc,{sx:-20,sy:-14});
  if(s=='wavy')paint(c,P(p=>{p.moveTo(-w-16,40);p.bezierCurveTo(-w-44,-h*.8,-w*.6,-h-44,0,-h-34);p.bezierCurveTo(w*.7,-h-34,w+44,-h*.7,w+16,40);p.bezierCurveTo(w+2,-20,w*.82,-h*.66,w*.12+q,-h*.86);p.bezierCurveTo(-w*.3,-h*.62,-w+6,-h*.5,-w-16,40);p.closePath()}),hc,{sx:-20,sy:-14});
  if(s=='bun'||s=='pigs'){paint(c,P(p=>{p.moveTo(-w-8,6);p.bezierCurveTo(-w-20,-h*.9,-w*.5,-h-28,0,-h-26);p.bezierCurveTo(w*.5,-h-28,w+20,-h*.9,w+8,6);p.bezierCurveTo(w-10,-h*.4,w*.5,-h*.62,q,-h*.62);p.bezierCurveTo(-w*.5,-h*.62,-w+10,-h*.4,-w-8,6);p.closePath()}),hc);c.strokeStyle=s=='pigs'?hc:'#cbb9ad';c.lineWidth=11;c.beginPath();c.moveTo(-26,-h-20);c.quadraticCurveTo(-60,-h*.9,-72,-h*.62);c.stroke()}
  if(s=='recede'||s=='bald'){for(const d of[-1,1])paint(c,P(p=>{p.moveTo(d*(w+8),18);p.bezierCurveTo(d*(w+24),-40,d*(w+10),-h*.66,d*(w*.66),-h*.78);p.bezierCurveTo(d*(w*.74),-h*.4,d*(w-16),-30,d*(w+8),18);p.closePath()}),hc,{shade:.08});if(s=='recede'){c.strokeStyle=hc;c.lineWidth=8;c.lineCap='round';for(const x of[-30,0,30]){c.beginPath();c.moveTo(x-44,-h*.9);c.quadraticCurveTo(x,-h-24,x+40,-h*.92);c.stroke()}}}
  if(s=='side')paint(c,P(p=>{p.moveTo(-w-6,0);p.bezierCurveTo(-w-20,-h*.8,-w*.8,-h-32,-w*.4,-h-30);p.bezierCurveTo(w*.4,-h-54,w+20,-h*.9,w+6,0);p.quadraticCurveTo(w-6,-h*.42,w*.8,-h*.52);p.bezierCurveTo(w*.3,-h*.5,-w*.3,-h*.62,-w*.55,-h*.84);p.quadraticCurveTo(-w*.8,-h*.5,-w-6,0);p.closePath()}),hc);
  if(s=='cap'){paint(c,P(p=>{p.moveTo(-w-10,-h*.34);p.bezierCurveTo(-w-14,-h*1.36,w+14,-h*1.36,w+10,-h*.34);p.quadraticCurveTo(0,-h*.62,-w-10,-h*.34);p.closePath()}),k.cap);paint(c,P(p=>{p.moveTo(-44+q,-h*.52);p.quadraticCurveTo(q,-h*.86,44+q,-h*.52);p.quadraticCurveTo(q,-h*.6,-44+q,-h*.52);p.closePath()}),k.hair,{shade:0,line:5});paint(c,el(0,-h*1.13,11,8),lite(k.cap),{line:4,shade:0})}}
 brows(c,F){const k=this.k,ink='#22142e',ey=-12,Ry=34*F.es;for(const s of[-1,1]){const ex=s*44+F.turn*s*-3;
   c.save();c.translate(ex+s*2,ey-Ry-20+F.by+(s<0&&this.mood=='smug'?-14:0)+(s<0&&this.mood=='sus'?-16:0));c.rotate(-s*F.bt);c.strokeStyle=k.browc||(k.obj?ink:k.hair=='#c5443f'?'#7c2a28':k.hair);c.lineWidth=k.brow;c.lineCap='round';c.beginPath();c.moveTo(-28,4);c.quadraticCurveTo(0,-8,28,4);c.stroke();c.restore()}
 }
 face(c,F,tx,oy=0,z=1){const k=this.k,sk=k.skin;c.save();c.translate(tx,oy);c.scale(z,z);const ink='#22142e',ey=-12;
  for(const s of[-1,1]){const ex=s*44+F.turn*s*-3,R=29*F.es,Ry=34*F.es;const E=el(ex,ey,R,Ry);c.fillStyle='#fffdf8';c.fill(E);c.save();c.clip(E);
   const px=ex+F.lx*13,py=ey+F.ly*13;c.fillStyle=ink;c.beginPath();c.arc(px,py,17*F.pu,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(px+6,py-7,5.5*Math.min(1.3,F.pu+.15),0,TAU);c.fill();
   const lu=F.blink?.8:F.lu,top=ey-Ry-4+(Ry*2+4)*lu;c.fillStyle=dark(sk,.1);c.beginPath();c.moveTo(ex-R-6,ey-Ry-20);c.lineTo(ex+R+6,ey-Ry-20);c.lineTo(ex+R+6,top+F.bt*s*-14);c.lineTo(ex-R-6,top+F.bt*s*14);c.closePath();c.fill();c.strokeStyle=ink;c.lineWidth=7;c.beginPath();c.moveTo(ex-R-6,top+F.bt*s*14);c.lineTo(ex+R+6,top+F.bt*s*-14);if(lu>.02)c.stroke();
   if(F.ll>.03){c.fillStyle=sk;c.beginPath();c.ellipse(ex,ey+Ry*1.75-F.ll*44,R*1.5,Ry,0,0,TAU);c.fill()}c.restore();c.strokeStyle=ink;c.lineWidth=5.5;c.stroke(E);
   if(k.lash){c.lineWidth=7;c.lineCap='round';c.beginPath();c.moveTo(ex+s*R*.8,ey-Ry*.6);c.lineTo(ex+s*(R+13),ey-Ry*.86);c.stroke()}
   }
  if(k.obj)this.brows(c,F);
  if(k.glasses){c.strokeStyle='#2b2238';c.lineWidth=7;for(const s of[-1,1]){const g=k.glasses=='round'?el(s*46,ey+2,44,44):rr(s*46-40,ey-32,80,66,16);c.save();c.globalAlpha=.16;c.fillStyle='#bfe9ff';c.fill(g);c.restore();c.stroke(g)}c.beginPath();c.moveTo(-6,ey-4);c.quadraticCurveTo(0,ey-10,6,ey-4);c.stroke()}
  if(!k.obj){c.strokeStyle=dark(sk,.42);c.lineWidth=7;c.lineCap='round';c.beginPath();c.moveTo(F.turn*8-2,16);c.quadraticCurveTo(F.turn*8+18+F.turn*6,38,F.turn*8-6,42);c.stroke()}
  // mouth
  const my=k.obj?56:78,o=clamp(F.open),W=30+F.wide*22-(o>.5?4:0),cu=F.cu;
  if(o<.09){c.strokeStyle=k.lip||ink;c.lineWidth=8;c.lineCap='round';c.beginPath();c.moveTo(-W*.85,my-cu*8);c.quadraticCurveTo(this.mood=='smug'?16:0,my+cu*18,W*.85,my-cu*(this.mood=='smug'?16:8));c.stroke()}
  else{const H=10+o*46,M=P(p=>{p.moveTo(-W,my-cu*6);p.bezierCurveTo(-W*.5,my-H*.35-cu*2,W*.5,my-H*.35-cu*2,W,my-cu*6);p.bezierCurveTo(W*.8,my+H*(.9+cu*.12),-W*.8,my+H*(.9+cu*.12),-W,my-cu*6);p.closePath()});c.fillStyle='#5a1226';c.fill(M);c.save();c.clip(M);c.fillStyle='#ff7b84';c.beginPath();c.ellipse(0,my+H*.85,W*.62,H*.42,0,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.roundRect(-W*.8,my-H*.5-6,W*1.6,H*.34+9,6);c.fill();c.restore();c.lineWidth=6;c.strokeStyle=k.lip||ink;c.stroke(M)}
  if(k.stache)paint(c,P(p=>{p.moveTo(0,52);p.bezierCurveTo(26,38,62,50,70,76);p.quadraticCurveTo(36,72,0,68);p.quadraticCurveTo(-36,72,-70,76);p.bezierCurveTo(-62,50,-26,38,0,52);p.closePath()}),'#8d8a92',{shade:0,line:5});
  if(this.mood=='nervous'||this.sweat)for(const[i,x]of[[0,84],[1,-88]]){const q=(F.t*.7+i*.5)%1;c.globalAlpha=1-q;paint(c,P(p=>{const y=-70+q*80;p.moveTo(x,y-20);p.quadraticCurveTo(x+16,y+6,x,y+10);p.quadraticCurveTo(x-16,y+6,x,y-20)}),'#8fd6ff',{shade:0,line:4});c.globalAlpha=1}
  if(this.mood=='angry'&&!k.obj){c.strokeStyle='#e0332f';c.lineWidth=8;c.save();c.translate(92,-92);const z=1+Math.sin(F.t*14)*.12;c.scale(z,z);c.beginPath();for(let i=0;i<4;i++){c.rotate(TAU/4);c.moveTo(6,18);c.quadraticCurveTo(6,6,18,6)}c.stroke();c.restore()}
  c.restore()}
 object(c,F,arm){const k=this.k,b=-300+F.bob*2.2;const kind=k.obj;const sk=k.skin,lim=dark(sk,.35);
  const X={wallet:170,card:205,piggy:185,phone:128,tablet:205,loan:150,bed:205,tread:155,knee:140,back:170,stomach:165,chicken:190}[kind],Y=b;
  for(const s of[-1,1]){line(c,[[s*70,b+110],[s*(80+Math.sin(F.t*2)*2),-60],[s*76,-22]],24,lim);paint(c,P(p=>{p.ellipse(s*92,-16,48,24,0,0,TAU)}),kind=='wallet'?'#f4f1ea':kind=='card'?'#20183f':dark(sk,.25))}
  const back=[],front=[];[-1,1].forEach((s,i)=>{const a=arm[i];const o=[c,s*(X-14),Y+10,s*(X-14)+s*a[0]*.8,Y+10+a[1]*.8,s,a[2]=='rest'?'fist':a[2],lim,lim,26,120];(a[2]=='rest'?back:front).push(o)});back.forEach(o=>this.arm(...o));
  c.save();c.translate(0,Y);c.rotate(F.tilt+F.lean);
  if(kind=='wallet'){const flap=.5+Math.sin(F.t*2.4)*.06+F.open*.4;
   paint(c,P(p=>{p.moveTo(-168,-96);p.lineTo(-150,-150-flap*34);p.quadraticCurveTo(0,-176-flap*40,150,-150-flap*34);p.lineTo(168,-96);p.closePath()}),dark(sk,.35));
   c.fillStyle='#1d0f16';c.beginPath();c.ellipse(0,-112,140,16+flap*14,0,0,TAU);c.fill();
   if(this.cash){paint(c,rr(-90,-190,150,110,6),'#79c98c');c.fillStyle='#2f7a48';c.font='900 56px Poppins';c.textAlign='center';c.fillText('$1',-15,-126)}
   else{c.save();const q=F.t*1.3;c.translate(40+Math.sin(q)*70,-215-Math.sin(q*2)*30);c.rotate(Math.sin(q)*.4);for(const s of[-1,1])paint(c,el(s*14,0,16*Math.abs(Math.cos(F.t*22))+4,12,s*.5),'#d9cdb8',{line:4,shade:0});paint(c,el(0,2,5,13),'#7c6a55',{line:3,shade:0});c.restore()}
   paint(c,P(p=>p.roundRect(-172,-108,344,262,[18,18,46,46])),sk,{sx:-26,sy:-20});c.setLineDash([16,12]);c.lineWidth=5;c.strokeStyle=lite(sk,.45);c.stroke(P(p=>p.roundRect(-154,-90,308,226,[10,10,34,34])));c.setLineDash([]);
   paint(c,P(p=>{p.moveTo(172,0);p.lineTo(112,0);p.quadraticCurveTo(84,24,112,48);p.lineTo(172,48);p.closePath()}),dark(sk,.2),{shade:0});paint(c,el(120,24,9,9),'#e9c04a',{shade:0,line:4});
   c.strokeStyle=dark(sk,.3);c.lineWidth=5;c.beginPath();c.moveTo(-150,110);c.lineTo(-118,86);c.lineTo(-128,118);c.stroke();this.face(c,F,-22+F.turn*14,-6,1.08)}
  if(kind=='card'){paint(c,P(p=>p.roundRect(-210,-150,420,290,36)),sk,{sx:-30,sy:-20});c.save();c.clip(P(p=>p.roundRect(-206,-146,412,282,34)));c.globalAlpha=.25;c.fillStyle='#ff5fa8';c.beginPath();c.arc(160,140,190,0,TAU);c.fill();c.fillStyle='#ffd34d';c.beginPath();c.arc(230,60,120,0,TAU);c.fill();c.restore();paint(c,rr(-180,-118,62,46,8),'#e9c04a',{shade:0,line:5});c.fillStyle='#fff';c.font='700 30px Poppins';c.textAlign='left';c.fillText('4400 1234',-176,118);this.face(c,F,F.turn*16,-14,1.1);paint(c,P(p=>{p.moveTo(0,150);p.lineTo(-44,124);p.lineTo(-44,178);p.closePath();p.moveTo(0,150);p.lineTo(44,124);p.lineTo(44,178);p.closePath()}),'#ff4f7b',{shade:0})}
  if(kind=='piggy'){for(const s of[-1,1])paint(c,P(p=>{p.moveTo(s*60,-128);p.quadraticCurveTo(s*96,-214,s*140,-176);p.quadraticCurveTo(s*150,-120,s*118,-88);p.closePath()}),dark(sk,.1));paint(c,el(0,10,190,156),sk,{sx:-30,sy:-24});paint(c,rr(-46,-142,92,18,9),'#8c3350',{shade:0,line:4});this.face(c,F,F.turn*14,-30,1);paint(c,el(F.turn*22,20,38,27),lite(sk,.3),{shade:0});c.fillStyle='#b34a6b';for(const s of[-1,1]){c.beginPath();c.ellipse(F.turn*22+s*13,20,6,9,0,0,TAU);c.fill()}}
  const fc=(x,y,z)=>this.face(c,F,x+F.turn*14,y,z);
  if(kind=='phone'){paint(c,rr(-130,-190,260,372,44),'#20183f',{sx:-20,sy:-14});paint(c,rr(-112,-168,224,328,28),sk,{line:5,shade:.08});c.fillStyle='#20183f';c.beginPath();c.roundRect(-34,-160,68,18,9);c.fill();for(const[i,q]of['#ff6a5e','#ffcf4d','#3fa66b','#9b62e0'].entries())paint(c,rr(-92+i*49,104,38,38,10),q,{line:4,shade:0});fc(0,-26,.94)}
  if(kind=='tablet'){paint(c,P(p=>{p.moveTo(-60,120);p.lineTo(60,120);p.lineTo(90,172);p.lineTo(-90,172);p.closePath()}),'#d9d6e2');paint(c,rr(-212,-156,424,294,34),'#fdfdff',{sx:-24,sy:-14});paint(c,rr(-190,-134,380,250,18),sk,{line:5,shade:.08});for(const[i,q]of['30%','40%','50%'].entries()){paint(c,rr(-172+i*118,56,108,48,12),['#3f7ff0','#9b62e0','#ff5b8a'][i],{line:4,shade:0});c.fillStyle='#fff';c.font='800 32px Poppins';c.textAlign='center';c.fillText(q,-118+i*118,92)}fc(0,-48,.86)}
  if(kind=='loan'){paint(c,rr(-150,-160,300,320,8),sk,{sx:-24,sy:-14});for(const y of[-176,150])paint(c,rr(-176,y,352,40,20),lite(sk,.4),{shade:.12});c.strokeStyle='#cdb98a';c.lineWidth=6;c.beginPath();for(let i=0;i<3;i++){c.moveTo(-110,-118+i*20);c.lineTo(i%2?70:110,-118+i*20)}c.stroke();fc(0,10,1);c.save();c.rotate(-.1);c.fillStyle='#e0332f';c.font='800 50px Poppins';c.textAlign='center';c.fillText('DEBT',0,136);c.restore();paint(c,P(p=>{p.moveTo(-46,-176);p.lineTo(46,-176);p.lineTo(0,-276);p.closePath()}),'#ff5fa8',{line:6});paint(c,el(0,-278,15,15),'#ffd43b',{line:4,shade:0})}
  if(kind=='bed'){paint(c,rr(-222,-196,444,330,40),'#8a5a3a',{sx:-24,sy:-14});paint(c,rr(-182,-150,364,190,62),sk,{sx:-20,sy:-12,shade:.08});fc(0,-66,1);paint(c,P(p=>{p.moveTo(-236,60);p.quadraticCurveTo(0,20,236,60);p.lineTo(236,150);p.quadraticCurveTo(0,176,-236,150);p.closePath()}),'#6f7fe6');for(const x of[-150,-50,50,150])paint(c,el(x,102,20,20),'#8f9cf2',{line:0,shade:0})}
  if(kind=='tread'){for(const x of[-128,128])line(c,[[x,150],[x*.8,-40]],24,'#55597a');paint(c,rr(-190,132,380,52,24),'#2b2d45');paint(c,rr(-166,-186,332,250,40),'#3a3d5c',{sx:-22,sy:-14});paint(c,rr(-138,-160,276,198,24),sk,{line:5,shade:.08});fc(0,-66,.94);for(const s of[-1,1])line(c,[[s*166,-20],[s*206,10]],26,'#ff5a3c')}
  if(kind=='knee'){paint(c,P(p=>{p.moveTo(-96,-200);p.lineTo(80,-200);p.bezierCurveTo(160,-120,170,-10,120,70);p.quadraticCurveTo(100,130,92,170);p.lineTo(-84,170);p.quadraticCurveTo(-90,60,-124,0);p.bezierCurveTo(-140,-90,-120,-140,-96,-200);p.closePath()}),sk,{sx:-24,sy:-14});paint(c,P(p=>{p.moveTo(-108,-214);p.lineTo(92,-214);p.lineTo(108,-140);p.lineTo(-120,-140);p.closePath()}),'#39415f');fc(6,-30,1.02);c.save();c.translate(74,82);c.rotate(-.6);paint(c,rr(-50,-16,100,32,16),'#f6d9b8',{shade:0,line:5});c.restore()}
  if(kind=='back'){paint(c,P(p=>{p.moveTo(-60,-200);p.bezierCurveTo(-200,-190,-200,-60,-150,20);p.quadraticCurveTo(-130,100,-146,165);p.lineTo(146,165);p.quadraticCurveTo(130,100,150,20);p.bezierCurveTo(200,-60,200,-190,60,-200);p.closePath()}),sk,{sx:-26,sy:-14});for(let i=0;i<5;i++)paint(c,rr(-13,-186+i*19,26,13,6),lite(sk,.3),{shade:0,line:3});for(let i=0;i<3;i++)paint(c,rr(-13,98+i*20,26,13,6),lite(sk,.3),{shade:0,line:3});fc(0,-14,1.08);paint(c,rr(70,80,70,58,8),'#fffdf6',{line:4});}
  if(kind=='stomach'){paint(c,P(p=>{p.moveTo(-60,-220);p.lineTo(0,-220);p.quadraticCurveTo(-6,-150,60,-160);p.bezierCurveTo(200,-180,220,20,150,110);p.bezierCurveTo(90,190,-90,190,-150,100);p.bezierCurveTo(-200,20,-190,-90,-110,-130);p.quadraticCurveTo(-64,-160,-60,-220);p.closePath()}),sk,{sx:-26,sy:-20});fc(0,-20,1.05);c.strokeStyle=dark(sk,.25);c.lineWidth=5;for(const x of[-90,90]){c.beginPath();c.arc(x,112,20,3.4,6);c.stroke()}}
  if(kind=='chicken'){for(const[x,y]of[[-150,-46],[-118,-78],[-176,-14]])paint(c,el(x,y,38,34),'#3f9d55',{sx:-8,sy:-6,line:5});paint(c,el(26,-60,164,112,-.06),sk,{sx:-26,sy:-18});c.strokeStyle='#a8682a';c.lineWidth=9;for(const x of[-70,20,110]){c.beginPath();c.moveTo(x-10,-150);c.lineTo(x+22,-132);c.stroke()}fc(20,-66,.96);for(let i=0;i<26;i++)paint(c,el(-170+(i*53)%340,58+(i*29)%40,12,7,i),'#fffdf6',{shade:0,line:3});c.save();c.globalAlpha=.78;paint(c,P(p=>{p.moveTo(-204,44);p.lineTo(204,44);p.lineTo(180,160);p.lineTo(-180,160);p.closePath()}),'#9fdcf5');c.restore();paint(c,rr(-214,30,428,28,12),'#4fa3d8');paint(c,rr(-60,82,120,50,8),'#fffdf6',{shade:0,line:4});c.fillStyle='#1b1030';c.font='800 32px Poppins';c.textAlign='center';c.fillText('THU',0,118)}
  c.restore();front.forEach(o=>this.arm(...o))}
}
