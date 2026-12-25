// cover.js - big, clear covers: huge words, giant faces, sunburst. Everything that matters sits inside y 250-1670 (Instagram's 3:4 grid crop).
const BG={red:['#ff6a4d','#c4122f'],blue:['#38c4ff','#1353d6'],purple:['#b45cff','#4a16b8'],green:['#3ddc84','#04795a'],orange:['#ffb52e','#f0590f'],pink:['#ff7ac0','#d11a72'],teal:['#2fe0d0','#04708f'],yellow:['#ffe14d','#ff9d0a']};
function star(n,r1,r2){return P(p=>{for(let i=0;i<n*2;i++){const a=i*Math.PI/n,r=i%2?r2:r1;p[i?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)}p.closePath()})}
function cover(v,k){const W=k.width=1080,H=k.height=1920,c=k.getContext('2d'),[a,b]=BG[v.bg],ink='#160a26';
 // words: "text" white, "*text" yellow, "#text" red slab
 const L=v.text.map(s=>{const m='*#'.includes(s[0])?s[0]:'',t=m?s.slice(1):s;c.font='800 200px Poppins';const w=c.measureText(t).width;return{t,m,z:Math.min(v.max||270,200*(m=='#'?890:965)/w)}});
 const room=v.room||590;let tot=L.reduce((q,l)=>q+l.z*1.04+(l.m=='#'?26:0),0);if(tot>room){L.forEach(l=>l.z*=room/tot);tot=room}
 const top=270,cy=v.cy||Math.max(1070,top+tot+(v.gap||400));
 let g=c.createRadialGradient(540,cy,80,540,cy,1250);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(0,0,W,H);
 c.save();c.translate(540,cy);c.globalAlpha=.17;c.fillStyle='#fff';for(let i=0;i<14;i++){c.beginPath();c.moveTo(0,0);const q=i*TAU/14+.1;c.lineTo(Math.cos(q)*2400,Math.sin(q)*2400);c.lineTo(Math.cos(q+.22)*2400,Math.sin(q+.22)*2400);c.fill()}c.restore();
 c.save();c.fillStyle=b;c.globalAlpha=.5;for(let y=0;y<16;y++)for(let x=0;x<28;x++){const r=15*(1-y/16);c.beginPath();c.arc(x*40+(y%2)*20,1910-y*34,r,0,TAU);c.fill()}c.restore();
 for(const q of v.cast){const K=CAST[q.id],A=new Actor(q.id,3);Object.assign(A,{flat:1,mood:q.mood,do:q.do||'idle',look:q.look||[0,0],turn:q.turn||0,open:q.open||0,wide:q.wide??.7,tilt:q.tilt||0,sweat:q.sweat,cash:q.cash,flip:q.flip});if(q.prop){A.prop=q.prop;A.propSide=q.ps||1}
  const dm=new OffscreenCanvas(4,4).getContext('2d');for(let i=0;i<120;i++)A.draw(dm,1.2);
  const o=new OffscreenCanvas(W,H),d=o.getContext('2d'),s=q.s||2.2,hy=K.obj?300:K.leg+K.torso+K.hh+34;d.translate(q.x,(q.y??cy)+hy*s);d.scale(s,s);A.draw(d,1.2);
  const w=new OffscreenCanvas(W,H),e=w.getContext('2d');e.drawImage(o,0,0);e.globalCompositeOperation='source-in';e.fillStyle='#fff';e.fillRect(0,0,W,H);
  c.save();c.shadowColor='rgba(15,5,35,.55)';c.shadowBlur=46;c.shadowOffsetY=14;c.drawImage(w,0,0);c.restore();for(let i=0;i<32;i++)c.drawImage(w,Math.cos(i*TAU/32)*15,Math.sin(i*TAU/32)*15);c.drawImage(o,0,0)}
 if(v.badge){const q=v.badge;c.save();c.translate(q.x,q.y);c.rotate(q.r??-.12);const R=q.R||170,p=star(16,R,R*.86);c.lineJoin='round';c.shadowColor='rgba(15,5,35,.5)';c.shadowBlur=30;c.lineWidth=26;c.strokeStyle=ink;c.stroke(p);c.shadowColor='transparent';c.fillStyle=q.c||'#ffe02e';c.fill(p);const T=q.t.split('|');let z=200;c.textAlign='center';c.textBaseline='middle';for(;z>30;z-=2){c.font=`800 ${z}px Poppins`;if(Math.max(...T.map(t=>c.measureText(t).width))<R*1.5&&z*T.length<R*1.45)break}c.fillStyle=q.f||ink;T.forEach((t,i)=>c.fillText(t,0,(i-(T.length-1)/2)*z*.95+z*.05));c.restore()}
 c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';for(const ps of[0,1]){let y=top;for(const l of L){const h=l.z*1.04+(l.m=='#'?26:0),m=y+h/2;c.save();c.translate(540,m);c.rotate(-.022);c.font=`800 ${l.z}px Poppins`;const w=c.measureText(l.t).width;
  if(l.m=='#'){const p=rr(-w/2-38,-h/2+8,w+76,h-10,26);if(!ps){c.lineWidth=26;c.strokeStyle=ink;c.stroke(p)}else{c.fillStyle='#ff2338';c.fill(p);c.fillStyle='#fff';c.fillText(l.t,0,l.z*.05)}}
  else if(!ps){c.lineWidth=l.z*.24;c.strokeStyle=ink;c.strokeText(l.t,0,l.z*.05+10);c.strokeText(l.t,0,l.z*.05)}else{c.fillStyle=l.m=='*'?'#ffe02e':'#fff';c.fillText(l.t,0,l.z*.05)}c.restore();y+=h}}
}
