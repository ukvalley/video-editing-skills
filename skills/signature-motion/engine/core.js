// signature-motion / core: maths, easing, palette, ball physics, geometric alphabet.
// Everything is a pure function of time in BEATS, so any frame can be rendered alone.
const PI=Math.PI,TAU=PI*2,BPM=CFG.bpm,BEAT=60/BPM,END=CFG.beats,VW=CFG.w>=CFG.h?Math.round(1080*CFG.w/CFG.h):1080,VH=CFG.w>=CFG.h?1080:Math.round(1080*CFG.h/CFG.w),TALL=VH>VW;
const P=Object.assign({base:'#FFC1E0',hero:'#FF3F22',cool:'#2337FF',warm:'#FFD23F',ink:'#15110F',paper:'#FFFFFF',soft:'#A9D8FF'},CFG.palette);
const F=Object.assign({display:'display',text:'text'},{}); // font families, files set in config.json
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, sg=(x,a,b)=>cl((x-a)/(b-a)), lp=(a,b,t)=>a+(b-a)*t;
const E={oe:x=>x>=1?1:1-2**(-10*x), ie:x=>x<=0?0:2**(10*x-10), oc:x=>1-(1-x)**3, ic:x=>x*x*x, oq:x=>1-(1-x)**5,
 ioc:x=>x<.5?4*x*x*x:1-(-2*x+2)**3/2, ioe:x=>x<=0?0:x>=1?1:x<.5?2**(20*x-10)/2:(2-2**(-20*x+10))/2,
 ios:x=>.5-.5*Math.cos(PI*x), ob:(x,s=1.9)=>1+(s+1)*(x-1)**3+s*(x-1)**2};
const spr=(x,k=5,w=11)=>x<=0?0:1-Math.exp(-k*x)*Math.cos(w*x);   // spring 0->1 with overshoot
const ring=(x,k=5,w=13)=>x<=0?0:Math.exp(-k*x)*Math.sin(w*x);     // wobble that settles to 0
const hash=(a,b=0,c=0)=>{let s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s)};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const mix=(a,b,t)=>{a=rgb(a);b=rgb(b);return'#'+a.map((v,i)=>Math.round(lp(v,b[i],t)).toString(16).padStart(2,'0')).join('')};
const lum=h=>{const[r,g,b]=rgb(h).map(v=>(v/255)**2.2);return .2126*r+.7152*g+.0722*b};
const SHD=CFG.palette?.shade||(CFG.palette?mix(P.ink,P.cool,.35):'#1a0f4a');const shC={};const shade=(h,k)=>shC[h+k]??=mix(h,lum(h)<.03?mix(SHD,'#FFFFFF',.2):SHD,k); // 3D side faces; override with palette.shade
let c; const mc=document.createElement('canvas').getContext('2d');
const disc=(x,y,r,f)=>{if(r<=0)return;c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,TAU);c.fill()};
const bg=f=>{if(bg.off)return;c.fillStyle=f;c.fillRect(-2,-2,VW+4,VH+4)};
function ball(x,y,r,s=1,ang=PI/2,f=P.hero){if(r<=0)return;c.save();c.translate(x,y);c.rotate(ang);c.scale(s,1/s);disc(0,0,r,f);c.restore()} // s>1 stretched along ang, volume kept
const font=(fam,size)=>`${size}px ${fam}`;
const setF=(fam,size)=>{c.font=font(fam,size);c.textBaseline='alphabetic';c.textAlign='left'};
const textW=(t,fam,size)=>{mc.font=font(fam,size);return mc.measureText(t).width};
const capH=(fam,size,t='H')=>{mc.font=font(fam,size);return mc.measureText(t).actualBoundingBoxAscent};
const IMG={}; // images from config.json "images", by key
// Bouncing path. keys: [beat,x,y(centre at rest),height of the hop that FOLLOWS]. Returns squash/stretch already solved.
// The first key is a start in mid-air (no squash) unless its 5th value is true: [0,x,y,300,true] = it begins with an impact.
function hop(b,keys,r){
 const n=keys.length;if(b<=keys[0][0])return{x:keys[0][1],y:keys[0][2],s:1,a:PI/2,k:-1};
 if(b>=keys[n-1][0])return{x:keys[n-1][1],y:keys[n-1][2],s:1,a:PI/2,k:n-1};
 let k=0;while(b>=keys[k+1][0])k++;const[t0,xa,ya,H=300]=keys[k],[t1,xb,yb]=keys[k+1],q=(b-t0)/(t1-t0);
 let x=lp(xa,xb,q),y=lp(ya,yb,q)-4*H*q*(1-q);const vy=(yb-ya)-4*H*(1-2*q);let a=Math.atan2(vy,(xb-xa)||1e-3),s=1+.26*cl(Math.abs(vy)/1700);
 const con=k==0&&!keys[0][4]?0:Math.exp(-(((q*(t1-t0))/.045)**2));if(con>.02){s=lp(s,1/1.5,con);a=lp(a,-PI/2,con);y=lp(y,ya+r-r/1.5,con)}return{x,y,s,a,k}}
// ---------- geometric monoline alphabet a-z (centre-lines, baseline y=0, x-height 260, ascender 364) ----------
const SW=64;const gl=(w,subs,o={})=>({w,subs,...o});
const line=(x1,y1,x2,y2)=>({L:Math.hypot(x2-x1,y2-y1),d:p=>{p.moveTo(x1,y1);p.lineTo(x2,y2)}});
const arc=(x,y,r,a,b,ccw=false)=>({L:r*Math.abs(b-a),d:p=>p.arc(x,y,r,a,b,ccw)});
const arch=(x0,r)=>{const cy=-228+r;return{L:PI*r-cy,d:p=>{p.arc(x0+r,cy,r,PI,TAU);p.lineTo(x0+2*r,0)}}};
const O=arc(130,-130,98,PI/2,PI/2+TAU+.03);
const G={
 a:gl(260,[line(228,0,228,-260),O]),b:gl(260,[line(32,0,32,-364),O]),c:gl(222,[arc(130,-130,98,-PI*.26,-PI*1.74,true)]),
 d:gl(260,[line(228,0,228,-364),O]),e:gl(258,[line(34,-130,256,-130),arc(130,-130,98,.2487,-PI*1.76,true)]),
 f:gl(186,[{L:272+60*PI*.62,d:p=>{p.moveTo(84,0);p.lineTo(84,-272);p.arc(144,-272,60,PI,PI*1.62)}},line(0,-228,176,-228)]),
 g:gl(260,[O,{L:264+98*PI*.76,d:p=>{p.moveTo(228,-260);p.lineTo(228,4);p.arc(130,4,98,0,PI*.76)}}]),
 h:gl(224,[line(32,0,32,-364),arch(32,80)]),i:gl(64,[line(32,0,32,-260)],{dot:32}),
 j:gl(118,[{L:290+58*PI*.6,d:p=>{p.moveTo(86,-260);p.lineTo(86,30);p.arc(28,30,58,0,PI*.6)}}],{dot:86}),
 k:gl(232,[line(32,0,32,-364),line(44,-96,204,-262),line(104,-152,226,34)],{clip:[-364,0]}),
 l:gl(64,[line(32,0,32,-364)]),m:gl(328,[line(32,0,32,-260),arch(32,66),arch(164,66)]),n:gl(224,[line(32,0,32,-260),arch(32,80)]),o:gl(260,[O]),
 p:gl(260,[line(32,104,32,-260),O]),q:gl(260,[line(228,104,228,-260),O]),r:gl(178,[line(32,0,32,-260),arc(112,-148,80,PI,PI*1.72)]),
 s:gl(176,[{L:98*PI*1.38+24,d:p=>{p.arc(94,-179,49,-PI*.1,-PI*1.5,true);p.lineTo(82,-130);p.arc(82,-81,49,-PI*.5,PI*.9)}}]),
 t:gl(168,[line(84,0,84,-344),line(0,-228,168,-228)]),u:gl(224,[{L:148+PI*80+148,d:p=>{p.moveTo(32,-260);p.lineTo(32,-112);p.arc(112,-112,80,PI,0,true);p.lineTo(192,-260)}}]),
 v:gl(256,[line(28,-300,127,34),line(228,-300,129,34)],{clip:[-260,0]}),w:gl(364,[line(30,-300,106,34),line(182,-300,108,34),line(182,-300,256,34),line(334,-300,258,34)],{clip:[-260,0]}),
 x:gl(244,[line(16,-298,228,38),line(228,-298,16,38)],{clip:[-260,0]}),y:gl(256,[line(28,-300,127,30),line(228,-300,106,112)],{clip:[-260,104]}),
 z:gl(216,[line(8,-228,208,-228),line(196,-250,20,-10),line(8,-32,208,-32)],{clip:[-260,0]}),
 C:gl(296,[arc(182,-182,150,-PI*.26,-PI*1.74,true)]),' ':gl(90,[]),
};
// Any character without geometry (capitals, digits, Devanagari...) falls back to the display font at matching cap height.
function layout(word,gap=34){let x=0;const o=[...word].map(ch=>{let w=G[ch]?.w,fs=0;if(!w){fs=100*364/capH(F.display,100);w=textW(ch,F.display,fs)}const g={ch,x,w,fs};x+=w+gap;return g});o.w=x-gap;return o}
function glyph(g,p,col){ // g = layout item, p = draw-on progress 0..1, origin at baseline-left
 if(p<=0)return;if(p>.985)p=1;const G1=G[g.ch];
 if(!G1){c.save();c.beginPath();c.rect(-20,-600*p,g.w+40,600*p+140*p);c.clip();c.fillStyle=col;setF(F.display,g.fs);c.fillText(g.ch,0,0);c.restore();return}
 c.save();if(G1.clip){c.beginPath();c.rect(-40,G1.clip[0],G1.w+80,G1.clip[1]-G1.clip[0]);c.clip()}
 c.strokeStyle=col;c.lineWidth=SW;c.lineCap='butt';c.lineJoin='round';
 for(const s of G1.subs){c.beginPath();s.d(c);if(p<.999)c.setLineDash([s.L*p,9999]);c.stroke();c.setLineDash([])}c.restore();if(G1.dot&&!g.noDot)disc(G1.dot,-336,40*E.ob(sg(p,.5,1)),col)} // g.noDot: the hero is the tittle
