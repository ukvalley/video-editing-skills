// signature-motion / acts: a vocabulary of scenes. Each is act(u, options), u = beats since the act began.
// Works in 16:9, 9:16, 1:1 (VW x VH stage, short side 1080). Colours only through P (palette roles).
const hyp=()=>Math.hypot(VW,VH)/2;
const fit=(w,share=.84,max=1)=>Math.min(max,VW*share/w);
// impact lines around a landing point
function burst(q,x,y,R=230,n=7,lw=16,col=P.ink,half=true,r0=70){if(q<=0||q>=1)return;c.strokeStyle=col;c.lineCap='butt';c.lineWidth=lw*(1-q);const r=E.oq(q);
 for(let i=0;i<n;i++){const a=half?PI+PI*(i+.5)/n:TAU*i/n,r1=r0+r*R,r2=r1-70*(1-q)-4;c.beginPath();c.moveTo(x+Math.cos(a)*r2,y+Math.sin(a)*r2);c.lineTo(x+Math.cos(a)*r1,y+Math.sin(a)*r1);c.stroke()}}

// ---- 1. BOUNCE WORD (4 beats) --- hero drops in, every landing prints a letter, it settles as the i-dot (or full stop).
// opts: word, bg, ink, exit:'flood' (hero grows to fill the screen over beats 3.5-4) | null
function bounceWord(u,{word='motion',bg:BG=P.base,ink=P.ink,exit='flood'}={}){
 bg(BG);const L=layout(word),ii=L.findIndex(g=>G[g.ch]?.dot),tit=ii>=0;if(tit)L[ii].noDot=true;const full=L.w+(tit?0:122),k=fit(full,.86);c.save();c.translate(VW/2,VH/2);c.scale(k,k);
 const X0=-full/2,FL=230,r=46,n=L.length,mid=i=>X0+L[i].x+L[i].w/2;
 const tx=tit?X0+L[ii].x+G[L[ii].ch].dot:X0+L.w+76,ty=tit?FL-336:FL-r;
 const lead=Math.min(3,tit?Math.max(ii,1):n),land=[...Array(lead).keys()].map(i=>.5+i*1.5/lead);
 const press=E.ios(sg(u,2.95,3.42))*(1-E.oe(sg(u,3.5,3.7))),settle=ring(u-2,4,15);
 land.forEach((h,i)=>burst(sg(u,h,h+.7),mid(i),FL-20,230,7,16,ink));
 L.forEach((g,i)=>{const h=i<lead?land[i]:tit&&i==ii?2:2.05+(i-lead)*Math.min(.16,.6/n),x=u-h;if(x<=0)return;
  let sy=lp(.25,1,spr(x,4.6,10)),sx=1/Math.pow(sy,.55);const wv=ring(u-2.7-i*.05,5,12)*.16;sy*=1+wv;sx*=1-wv*.4;
  if(i==ii){sy*=1-.17*settle-.42*press;sx*=1+.1*settle+.24*press}
  c.save();c.translate(X0+g.x+g.w/2,FL);c.scale(sx,sy);c.translate(-g.w/2,0);glyph(g,E.oq(cl(x/.85)),ink);c.restore()});
 let x,y,s=1,a=PI/2,R=lp(92,r,E.ioc(sg(u,.5,2)));
 if(u<land[0]){const q=u/land[0];x=mid(0)-70*(1-q);y=lp(-VH/2/k+R*1.6,FL-R,q*q*.86+q*.14);s=1+.34*q;a=Math.atan2(1,.12)}
 else if(u<2){const h=hop(u,[...land.map((t,i)=>[t,mid(i),FL-R,i==lead-1?300:410,true]),[2,tx,ty]],R);({x,y,s,a}=h)}
 else{x=tx;R=r;if(tit){const sq=1-.17*settle-.42*press,wv=ring(u-2.7-ii*.05,5,12)*.16;s=1-.2*settle-.3*press;y=FL-260*sq*(1+wv)-30*(1-press*.6)-R*s}else{s=1-.2*settle-.3*press;y=FL-r*s}
  if(exit=='flood'){const q=sg(u,3.5,4);if(q>0){const e=E.ie(q);s=lp(1.35,1,E.oc(q));y=lp(y,0,E.ioc(q))-150*Math.sin(PI*q)*(1-q);x=lp(x,0,E.ioc(q));R=r*(1+.6*q)+e*hyp()*1.15/k}}}
 ball(x,y,R,s,a);c.restore()}

// ---- 2. QUILT -> LANDSCAPE (8 beats) --- tiles pop over a hero-coloured flood, turn on beats 1-3, tilt into 3D at 3.05-4,
// the hero hops one column per beat 4-7, jumps out at 7.5-8. opts: next (bg of the landscape), colors, seed, exit
const HOPS=[[3.35,0,0],[4,.5,.5],[5,2.5,-.5],[6,1.5,2.5],[7,-1.5,1.5]],mir=i=>i>=0?i:-1-i;
function motif({k,b,f,f2}){const q=(r,col)=>{c.fillStyle=col;c.beginPath();c.moveTo(-.5,-.5);c.arc(-.5,-.5,r,0,PI/2);c.fill()};
 if(k==0)q(1,f);else if(k==1){q(1,f);q(.66,b);q(.33,f2)}
 else if(k==2){for(const[x,col]of[[-.5,f],[0,f2]]){c.fillStyle=col;c.beginPath();c.arc(x,0,.5,-PI/2,PI/2);c.fill()}}
 else if(k==3){q(1,f);c.fillStyle=f2;c.beginPath();c.moveTo(.5,.5);c.arc(.5,.5,.5,PI,PI*1.5);c.fill()}
 else{c.fillStyle=f;c.beginPath();c.moveTo(-.5,-.5);c.lineTo(.5,-.5);c.lineTo(-.5,.5);c.fill();disc(0,0,.2,f2)}}
function quilt(u,{next=P.warm,seed=0,colors=[P.paper,P.cool,P.base,P.ink,P.warm,P.hero,P.soft],exit=true}={}){
 const tilt=E.ioc(sg(u,3.05,4.05)),yaw=PI/4*tilt+Math.max(0,u-3.5)*.16*tilt,pit=lp(PI/2,.60,tilt),small=TALL?.8:1;
 let Z=lp(150,120,E.oq(sg(u,0,1.2)))*(1+.02*u)*lp(1,.84*small,tilt);for(const k of[5,6,7])Z*=1+.03*E.oe(sg(u,k,k+.4));
 bg(u<1.4?P.hero:mix(P.base,next,tilt));
 const style=(i,j)=>{const a=mir(i),d=mir(j),lo=Math.min(a,d),hi=Math.max(a,d);if(hi==0)return{k:0,b:P.paper,f:P.hero,f2:P.hero};
  const n=colors.length,bi=Math.floor(hash(lo+11+seed,hi+5)*n),fi=(bi+1+Math.floor(hash(lo+3+seed,hi+7)*(n-1)))%n;let g=(fi+2)%n;if(g==bi)g=(g+1)%n;return{k:[0,1,2,3,4,1,0][Math.floor(hash(lo+seed,hi,9)*7)],b:colors[bi],f:colors[fi],f2:colors[g]}};
 const rise=E.oq(sg(u,3.3,4.1))*(exit?1-E.ioc(sg(u,7.45,7.95)):1);
 const terr=(i,j)=>{const d0=Math.hypot(i+.5,j+.5);let h=.35+1.05*hash(i+20+seed,j+40)*sg(d0,2.4,4.4)+.28*Math.sin(u*1.7+i*.9+j*.7);
  for(let k=1;k<HOPS.length;k++){const[t,x,y]=HOPS[k],d=Math.hypot(i+.5-x,j+.5-y),q=u-t-d*.09;if(q>0)h-=Math.exp(-3.1*q-d*.13)*Math.cos(q*8.5)*.6*Math.min(1,q*30)}return h*rise};
 const cs=Math.cos(yaw),sn=Math.sin(yaw),sp=Math.sin(pit),cp=Math.cos(pit),X=(x,y)=>VW/2+(x*cs-y*sn)*Z,Y=(x,y,z)=>VH/2+10*tilt+((x*sn+y*cs)*sp-z*cp)*Z;
 const NX=tilt>0?7:Math.ceil(VW/2/Z)+1,NY=tilt>0?(TALL?8:6):Math.ceil(VH/2/Z)+1,cells=[];for(let i=-NX;i<NX;i++)for(let j=-NY;j<NY;j++)cells.push([(i+.5)*sn+(j+.5)*cs,i,j,i+.5,j+.5]);cells.sort((p,q)=>p[0]-q[0]);
 let bx=0,by=0,bz=0,br=1,bs=1;const show=u>=3.05;
 if(show){br=lp(1,.6,E.ioc(sg(u,3.05,3.9)));let k=0;while(k<HOPS.length-1&&u>=HOPS[k+1][0])k++;const HH=q=>q==0?0:terr(Math.floor(HOPS[q][1]),Math.floor(HOPS[q][2]));
  if(k==HOPS.length-1){const[,x,y]=HOPS[k],q=exit?sg(u,7.5,8.02):0;bx=x;by=y;bz=HH(k)+(q>0?E.ic(q)*3+q*9*(TALL?1.7:1):0);bs=q>0?1.45:lp(1,.68,exit?E.ios(sg(u,7.2,7.5)):0);bs*=1-.35*Math.max(0,ring(u-7,9,16))}
  else{const A=HOPS[k],D=HOPS[k+1],q=Math.max(0,(u-A[0])/(D[0]-A[0])),dw=k==0?0:.16,v=cl((q-dw)/(1-dw));bx=lp(A[1],D[1],v);by=lp(A[2],D[2],v);bz=lp(HH(k),HH(k+1),v)+(k==0?1.5:2.7)*4*v*(1-v);bs=1+.24*Math.abs(1-2*v)*(v>0?1:0);if(v==0&&k>0)bs=lp(.62,1,sg(q,0,dw))}}
 const hero=()=>{const px=X(bx,by),py=Y(bx,by,bz)-br*Z*bs*tilt*cp,r=br*Z;ball(px,py,r,bs,PI/2);if(tilt>.02){c.save();c.translate(px,py);c.scale(1/bs,bs);c.beginPath();c.arc(0,0,r,0,TAU);c.clip();c.globalAlpha=tilt;c.fillStyle=mix(P.hero,'#000000',.2);c.beginPath();c.arc(0,0,r*1.02,0,TAU);c.arc(-r*.2,-r*.26,r,0,TAU,true);c.fill('evenodd');disc(-r*.36,-r*.42,r*.17,mix(P.hero,'#FFFFFF',.8));c.restore()}};
 const bd=bx*sn+by*cs;let drawn=!show;
 for(const[ry,i,j,x,y]of cells){const d=Math.hypot(x,y);if(!drawn&&ry>bd+1.05){hero();drawn=true}
  let st=style(i,j);if(tilt>0&&mir(i)+mir(j)>0){st={...st};for(const k of['b','f','f2'])if(st[k]==P.hero)st[k]=mix(P.hero,k=='b'?P.soft:P.paper,E.ios(sg(u,3.1,3.8)))} // hero colour leaves the tiles so the ball reads
  let s=E.ob(sg(u,d*.055,.5+d*.055),1.3);if(d>4.7)s*=1-E.ic(sg(u,2.95+Math.max(0,12-d)*.035,3.4+Math.max(0,12-d)*.035));if(exit)s*=1-E.ic(sg(u,7.45+d*.045,7.75+d*.045));if(s<=.01)continue;
  let rot=0;for(let k=1;k<4;k++){const q=u-k-d*.035;rot+=PI/2*(q>0?spr(q*1.2,6.5,9):0)}
  const h=terr(i,j)-(exit?6*E.ic(sg(u,7.4+d*.04,7.95+d*.04)):0),px=X(x,y),py=Y(x,y,h),hh=.5*s;
  if(tilt>0){const depth=(h+1.9*E.oc(sg(u,3.2,4)))*cp*Z,V=(a,b)=>[px+(a*cs-b*sn)*Z*hh,py+(a*sn+b*cs)*sp*Z*hh],a=V(-1,1),e=V(1,1),f=V(1,-1);c.lineWidth=.8;
   for(const[p,q,sh]of[[a,e,.2],[e,f,.52]]){c.fillStyle=c.strokeStyle=shade(st.b,sh);c.beginPath();c.moveTo(p[0],p[1]);c.lineTo(q[0],q[1]);c.lineTo(q[0],q[1]+depth);c.lineTo(p[0],p[1]+depth);c.closePath();c.fill();c.stroke()}}
  c.save();c.transform(cs*Z*s,sn*sp*Z*s,-sn*Z*s,cs*sp*Z*s,px,py);const o=tilt>0?.5:.504;c.fillStyle=st.b;c.fillRect(-o,-o,2*o,2*o);c.beginPath();c.rect(-o,-o,2*o,2*o);c.clip();c.scale(i>=0?1:-1,j>=0?1:-1);
  const ctr=mir(i)==0&&mir(j)==0;if(ctr&&show){c.fillStyle=P.paper;c.fillRect(-.5,-.5,1,1)}else{c.rotate(ctr?0:rot);motif(st)}c.restore();
  if(show&&tilt>.2&&Math.abs(x-bx)<1.1&&Math.abs(y-by)<1.1){c.save();c.transform(cs*Z,sn*sp*Z,-sn*Z,cs*sp*Z,px,py);c.beginPath();c.rect(-.5*s,-.5*s,s,s);c.clip();c.globalAlpha=.42*tilt;disc(bx-x,by-y,br*.95/(1+Math.max(0,bz-h)*.12),P.ink);c.restore()}}
 if(!drawn)hero()}

// ---- 3. WORDS THAT DO WHAT THEY SAY (1 beat each; put a hard cut in config.cuts at every boundary) ----
// squash: call from u=-0.28 (with bg.off=true over the previous scene) so the word is already up on the beat; hit at .5
function squash(u,{word='SQUASH',bg:BG=P.warm,ink=P.ink}={}){bg(BG);const up=E.oq(sg(u,-.28,.15)),v=u-.5,S=400,tw=textW(word,F.display,S),ch=capH(F.display,S,word),tallH=VH*(TALL?.42:.66),flat=VH*(TALL?.13:.2),base=VH/2+tallH/2+VH*.04;
 let h=tallH*up,w=VW*.6;if(v>0){const k=spr(v,6,15);h=lp(tallH,flat,k);w=lp(VW*.6,VW*.9,k)}
 c.save();c.translate(VW/2,base);c.scale(w/tw,h/ch);setF(F.display,S);c.fillStyle=ink;c.fillText(word,-tw/2,0);c.restore();
 const top=base-h,r=110;if(v<0){const q=sg(u,.12,.5);if(q>0)ball(VW/2,lp(-160,top-r,q*q),r,1.32)}
 else{ball(VW/2+v*VW*.2,top-r*lp(.55,1,sg(v,0,.1))-E.oc(cl(v/.5))*VH*.6,r,v<.1?lp(.55,1.25,v/.1):lp(1.25,1,sg(v,.1,.4)));burst(sg(v,0,.45),VW/2,top,340,8,20,ink)}}
// stretch: hero grabs the last letter and pulls; a wide pulse then runs back through the word
function stretch(u,{word='STRETCH',bg:BG=P.base,ink=P.ink}={}){bg(BG);const S=400,pull=spr(u-.08,6.6,9.5),W=lp(VW*.2,VW*(TALL?.7:.75),Math.max(0,pull)),x0=VW*.06,r=VW*.0385*(TALL?1.4:1),ch=capH(F.display,S,word),H=VH*(TALL?.3:.62)*(1-.12*Math.max(0,pull));setF(F.display,S);
 const w0=[...word].map(q=>c.measureText(q).width+10),n=Math.max(1,w0.length-1),wt=w0.map((w,i)=>w*(1+1.6*Math.exp(-(((i/n-lp(1.25,.1,E.ios(sg(u,.05,1))))/.2)**2)))),sm=wt.reduce((a,q)=>a+q),base=VH/2+H/2;let x=x0;c.fillStyle=ink;
 [...word].forEach((q,i)=>{const w=wt[i]/sm*W;c.save();c.translate(x,base);c.scale(w/w0[i],H/ch);c.fillText(q,5,0);c.restore();x+=w});
 c.strokeStyle=P.hero;c.lineWidth=14;c.beginPath();c.moveTo(x+18,base-H);c.lineTo(x+18,base);c.stroke();ball(x+22+r,VH/2,r,1+cl(Math.abs(pull-spr(u-.12,6.6,9.5))*2.4,0,.6),0)}
// loop: rings of the word counter-rotate round the hero
function loop(u,{word='LOOP',bg:BG=P.ink,colors=[P.warm,P.base,P.paper,P.soft,P.cool]}={}){bg(BG);const size=128,N=Math.ceil((hyp()-100)/138);setF(F.display,size);
 for(let k=N-1;k>=0;k--){const q=E.ob(sg(u,.02+k*.05,.42+k*.05),1.4);if(q<=0)continue;const R0=150+k*138,R=R0*q,t=word+' ',n=Math.max(1,Math.round(TAU*R0/(c.measureText(t).width+14))),str=t.repeat(n),tot=c.measureText(str).width;
  let a=(k%2?-1:1)*(E.ios(sg(u,-.1,1.05))*1.3+u*.35)+k;c.fillStyle=colors[k%colors.length];for(const g of str){const w=c.measureText(g).width,da=w/tot*TAU;a+=da/2;if(g!=' '){c.save();c.translate(VW/2,VH/2);c.rotate(a);c.translate(0,-R);c.scale(q,q);c.fillText(g,-w/2,0);c.restore()}a+=da/2}}
 disc(VW/2,VH/2,lp(74,92,spr(u,5,12)),P.hero)}
// hold: everything stops, hero = full stop. Mute the music here; the next beat is the drop. holdDot() gives the dot for a match cut.
const holdGeo=word=>{const L=layout(word),k=fit(L.w+122,.78,1.5),X=(VW-(L.w+122)*k)/2,Y=VH/2+182*k;return{L,k,X,Y,x:X+(L.w+76)*k,y:Y-46*k,r:46*k}};
function hold(u,{word='hold',bg:BG=P.paper,ink=P.ink}={}){bg(BG);const g=holdGeo(word),q=E.oe(sg(u,0,.17));g.L.forEach(l=>{c.save();c.translate(g.X+l.x*g.k,g.Y);c.scale(g.k,g.k);glyph(l,E.oe(sg(u,0,.2)),ink);c.restore()});disc(lp(VW/2,g.x,q),lp(VH/2,g.y,q),lp(80,g.r,q),P.hero)}

// ---- 4. LIQUID METAL (4 beats) --- match-cuts from a dot {x,y,r}, ends as a flat hero disc r=150 at centre
function liquid(u,{from=holdGeo('hold'),res=1}={}){const w=Math.round((tileRes||W)*res),h=Math.round(w*VH/VW);L5(16+u,w,h,[(from.x-VW/2)/270,-(from.y-VH/2)/270,from.r/270]);c.drawImage(g5,0,0,VW,VH)}
let tileRes=0;

// ---- 5. RUNNER (4 beats, starts from a flat disc r=150 at centre) --- the hero grows limbs, runs, clears an obstacle at beat 2-3
// opts: bg, hills, ground, obstacle(x,y,scale)=>draw your own (product, problem, price tag...)
function limb(hx,hy,fx,fy,l1,l2,dir,w,col=P.ink){const dx=fx-hx,dy=fy-hy,d=Math.min(Math.hypot(dx,dy),l1+l2-.5),a=Math.atan2(dy,dx),k=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*Math.max(d,1)),-1,1)),kx=hx+Math.cos(a-dir*k)*l1,ky=hy+Math.sin(a-dir*k)*l1,ex=hx+Math.cos(a)*d,ey=hy+Math.sin(a)*d;
 c.strokeStyle=col;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.beginPath();c.moveTo(hx,hy);c.quadraticCurveTo(kx+(kx-(hx+ex)/2)*.35,ky+(ky-(hy+ey)/2)*.35,ex,ey);c.stroke();return[ex,ey]}
function bezierHurdle(x,y,s){c.save();c.translate(x,y);c.scale(1,s);c.strokeStyle=P.ink;c.lineWidth=28;c.lineCap='butt';c.beginPath();c.moveTo(-150,0);c.bezierCurveTo(-60,0,-90,-190,0,-190);c.bezierCurveTo(90,-190,60,0,150,0);c.stroke();c.lineWidth=7;c.beginPath();c.moveTo(-130,-190);c.lineTo(130,-190);c.stroke();c.fillStyle=P.paper;for(const q of[-130,130]){c.beginPath();c.arc(q,-190,17,0,TAU);c.fill();c.stroke()}c.fillRect(-19,-209,38,38);c.strokeRect(-19,-209,38,38);c.restore()}
function eyes(x,y,s,look=0,blink=1){for(const e of[0,1]){c.save();c.translate(x+(-48+e*96+look*(56-e*8))*s,y);c.scale(s,s*blink);disc(0,0,38,P.paper);disc(12*look,2,19,P.ink);disc(12*look+6,-5,6,P.paper);c.restore()}}
function runner(u,{bg:BG=P.base,hills=[P.cool,mix(P.cool,'#FFFFFF',.27)],ground=P.ink,obstacle=bezierHurdle,speed=1500}={}){
 const on=E.ob(sg(u,.02,.42),1.5),GY=VH/2+(TALL?430:340),dist=u<.3?0:(u-.3)*speed,dn=(1-E.oq(sg(u,0,.55)))*(VH-GY+500);bg(BG);
 const J0=1.98,J1=2.95,j=sg(u,J0,J1),air=u>J0&&u<J1,jy=air?1000*j*(1-j):0,wrap=(x,per,off)=>((x%per)+per)%per-off,up=TALL?-260:0;
 disc(VW*.77,GY-550+up+dn*.6,150*E.oq(sg(u,0,.55)),P.warm);
 for(let i=0;i<4;i++){const x=wrap(i*760-dist*.12,3040,400),y=GY-670+up+hash(i+4)*170-dn*.7;c.fillStyle=P.paper;c.beginPath();c.roundRect(x,y,330,64,32);c.roundRect(x+70,y-46,170,90,45);c.fill()}
 for(let i=0;i<7;i++)disc(wrap(i*430-dist*.3,3010,500),GY+90+dn,230+hash(i,3)*170,hills[i%2]);
 for(let i=0;i<9;i++){const x=wrap(i*400-dist*.62,3600,500),h=150+hash(i,8)*150,y=GY-h+dn*1.4;c.fillStyle=P.ink;c.fillRect(x-7,y,14,h+60);const col=i%3?P.paper:P.warm;if(hash(i,2)>.5)disc(x,y,72,col);else{c.fillStyle=col;c.beginPath();c.moveTo(x-74,y+60);c.lineTo(x,y-110);c.lineTo(x+74,y+60);c.fill()}}
 c.fillStyle=ground;c.fillRect(-2,GY+dn,VW+4,VH);for(let i=0;i<9;i++){c.fillStyle=P.cool;c.beginPath();c.roundRect(wrap(i*330-dist,2970,400),GY+70+dn+(i%3)*42,130+hash(i)*120,14,7);c.fill()}
 {const x=VW/2+((J0+J1)/2-u)*speed;if(x>-500&&x<VW+500)obstacle(x,GY+dn,E.ob(sg(u,1.1,1.5)))}
 const run=sg(u,.3,.55),R=150,x=VW/2,crouch=E.ios(sg(u,1.78,1.95))*(1-E.oe(sg(u,1.97,2.1)))+Math.exp(-(((u-3)/.09)**2)),stand=lp(VH/2,GY-R-150,E.ioc(sg(u,.05,.45))),y=stand-Math.abs(Math.sin(TAU*u))*30*run*(air?0:1)-jy+60*crouch-(air?10:0),st=1-.16*crouch+(air?.1*(1-2*Math.abs(j-.5)):0)+.045*Math.sin(TAU*u*2)*run;
 const foot=o=>{const q=((u+o)%1+1)%1;let fx,fy,an;if(q<.42){fx=lp(170,-190,q/.42);fy=0;an=0}else{const k=(q-.42)/.58;fx=lp(-190,170,E.ios(k));fy=-150*Math.sin(PI*k)**1.2-40*Math.sin(TAU*k)*(k<.5?1:0);an=lp(1,-.35,k)*Math.sin(PI*k)}
  let X=x+fx*run+(1-run)*(o?55:-55),Y=GY-14+fy*run,A=an*run;if(air){const t=Math.sin(PI*j);X=lp(X,x+(o?90:-60),t);Y=lp(Y,y+R+75+(o?0:20),Math.min(1,t*1.6));A=lp(A,.3,t)}return[X,Y,A]};
 const legO=(o,col)=>{const hx=x+(o?34:-34),hy=y+R*.72*st,f=foot(o),e=limb(hx,hy,lp(hx,f[0],on),lp(hy,f[1]-22,on),125,125,1,30);c.save();c.translate(...e);c.rotate(f[2]);c.scale(on,on);c.fillStyle=col;c.beginPath();c.moveTo(-34,-20);c.lineTo(18,-20);c.quadraticCurveTo(66,-14,72,24);c.lineTo(-36,24);c.closePath();c.fill();c.fillStyle=P.ink;c.fillRect(-36,18,108,11);c.restore()};
 const armO=(o,front)=>{const sw=Math.sin(TAU*(u+o))*run,hx=x+(front?-88:60),hy=y+42,t=air?Math.sin(PI*j):0;let tx=lp(hx+sw*(front?105:130)*on,x+(front?-235:225),t),ty=lp(hy+lp(95,88-Math.abs(sw)*30,run)*on,y-120,t);const l=lp(88,120,t);[tx,ty]=limb(hx,hy,tx,ty,l,l,-1,24*cl(on));disc(tx,ty,21*on,P.paper);c.strokeStyle=P.ink;c.lineWidth=8;c.beginPath();c.arc(tx,ty,21*on,0,TAU);c.stroke()};
 if(on>0){armO(.5,false);legO(.5,P.warm);legO(0,P.paper)}ball(x,y,R,st);
 const eo=E.ob(sg(u,.12,.4),2),bl=1-.95*Math.exp(-(((u-1.35)/.05)**2));c.save();c.translate(x,y);c.rotate(air?0:.12*run);eyes(0,-34,eo,run,bl*(air?1.15:1));if(eo>0){c.fillStyle=P.ink;c.beginPath();c.ellipse(lp(0,56,run),30,(air?34:30)*eo,(air?40:22)*eo,0,0,PI);c.fill()}c.restore();if(on>0)armO(0,true);
 for(let k=1;k<8;k++){const t=k*.5;if(t>J0-.1&&t<J1)continue;const q=sg(u,t,t+.5);if(q>0&&q<1)for(let i=0;i<4;i++)disc(x-60-i*34-(u-t)*speed*.83,GY-14-i%2*22-q*45,(26-i*4)*(1-q),P.paper)}}

// ---- 6. MOSAIC PULL-BACK (about 3.4 beats) --- the current scene shrinks into a wall of every scene playing, then all collapse into the dot
// tiles: [[fn,loopFrom,loopLen],...]; call prepMosaic(u,tiles) from prepare(b). main(u) draws the live centre tile.
let tcv=[];function prepMosaic(u,tiles){const save=c,w=Math.round(W*.4),h=Math.round(w*VH/VW);tiles.forEach((t,i)=>{const x=tcv[i]??=document.createElement('canvas').getContext('2d');if(x.canvas.width!=w){x.canvas.width=w;x.canvas.height=h}c=x;c.setTransform(w/VW,0,0,h/VH,0,0);tileRes=w;const q=u+i*.37;t[0](t[1]+((q%t[2])+t[2])%t[2])});tileRes=0;c=save}
function mosaic(u,{main,n,bg:BG=P.ink,endScale=TALL?.26:.17}={}){ // zoom 0-1.6, hold, tiles->dots 1.85-2.4, implode 2.65-3.37
 const z=E.ioe(sg(u,0,1.6)),S=Math.exp(lp(0,Math.log(endScale),z))*(1-.05*sg(u,1.35,2.65)),imp=E.ioc(sg(u,2.65,3.37)),rot=-.16*E.ioc(sg(u,.15,1.45))-.05*sg(u,1.25,2.85),TG=130,D=Math.min(VW,VH)*.52;bg(BG);c.save();c.translate(VW/2,VH/2);c.rotate(rot-imp*1.6);c.scale(S,S);
 const N=4;for(let j=-N;j<=N;j++)for(let i=-N;i<=N;i++){const d=Math.hypot(i*(TALL?1:1.5),j*(TALL?1.5:1)),m=E.ioc(sg(u,1.85+d*.05,2.27+d*.05)),jump=ring(u-1.6-d*.07,5,13),w=lp(VW,D,m),h=lp(VH,D,m),k=Math.pow(imp,1+.25*(4-Math.min(4,d)));
  c.save();c.translate(i*(VW+TG)*(1-k),j*(VH+TG)*(1-k));const sc=(1+.1*jump)*lp(1,.9,k);c.scale(sc,sc);c.beginPath();c.roundRect(-w/2,-h/2,w,h,Math.max(0,lp(z*70,D/2,m)));
  if(m<1){c.save();c.clip();if(i||j)c.drawImage(tcv[(((i*5+j*3)%n)+n)%n].canvas,-VW/2,-VH/2,VW,VH);else{c.translate(-VW/2,-VH/2);main(u);c.translate(VW/2,VH/2)}if(m>0)disc(0,0,E.oc(m)*hyp()*1.03,P.hero);c.restore()}else{c.fillStyle=P.hero;c.fill()}c.restore()}c.restore()}
const mosaicDotR=()=>Math.min(VW,VH)*.26*(TALL?.26:.17)*.95*.9; // radius it leaves behind, for signOff

// ---- 7. SIGN-OFF (5+ beats; leave 3 or more to read) --- dot slams, name bursts out, dot hops round to be the full stop, line rises, it blinks
// opts: word, line, bg, from (previous bg), fromR (dot radius at the start), eyes, logo (image key drawn above the word)
function signOff(u,{word='brand',line='',bg:BG=P.base,from=P.ink,ink=P.ink,fromR=46,eyes:face=true,slam=.28,logo}={}){
 bg(from);const L=layout(word),full=L.w+122,k=fit(full),v=u-slam,op=E.oe(sg(v,0,.5));if(op>0)disc(VW/2,VH/2,op*hyp()*1.12,BG);
 const FL=VH/2+(line?100:150)*Math.max(k,.7),r=46;c.save();c.translate(VW/2,FL);c.scale(k,k);const X0=-full/2,PX=X0+L.w+76;
 L.forEach((g,i)=>{const gx=X0+g.x+g.w/2,x=v-Math.abs(gx)/(full/2)*.24;if(x<=0)return;let sy=lp(.1,1,spr(x,4.6,10.5)),sx=1/Math.pow(Math.max(sy,.3),.5);const wv=ring(v-3-i*.06,5,12)*.13;sy*=1+wv;sx*=1-wv*.4;c.save();c.translate(gx,0);c.scale(sx,sy);c.translate(-g.w/2,0);glyph(g,E.oq(cl(x/.8)),ink);c.restore()});
 let h,R=r;if(v<0){const q=u/slam;h={x:0,y:lp((VH/2-FL)/k,-r,q*q)-60*Math.sin(PI*q),s:1+.3*q,a:PI/2};R=lp(fromR/k,r,q)}
 else if(v<1.12)h=hop(v,[[0,0,-r,330,true],[.5,PX*.52,-r,190],[.9,PX,-r,46],[1.12,PX,-r]],r);
 else{const q=sg(v,2.72,3.12),s=1+.14*Math.sin(TAU*q)-.3*Math.max(0,ring(v-3.12,8,14));h={x:PX,y:-r-280*q*(1-q)+(q>=1?r*(1-s):0),s,a:PI/2}}
 ball(h.x,h.y,R,h.s,h.a);
 if(face){const eo=E.ob(sg(v,3.05,3.4),2.2),bl=1-.95*Math.exp(-(((v-3.95)/.06)**2)),lk=E.ioc(sg(v,3.5,3.7));if(eo>0)for(const e of[-1,1]){c.save();c.translate(h.x+e*16,h.y-8);c.scale(eo,eo*bl);disc(0,0,13,P.paper);disc(lp(-4,0,lk),1,6.8,P.ink);c.restore()}}
 c.restore();if(logo&&IMG[logo]){const q=E.ob(sg(v,.5,.95),1.6),im=IMG[logo],hh=VH*.13,ww=hh*im.width/im.height;if(q>0){c.save();c.translate(VW/2,FL-420*k-hh/2);c.scale(q,q);c.drawImage(im,-ww/2,-hh/2,ww,hh);c.restore()}}
 if(line)riseText(v-.45,line,VW/2,FL+(TALL?150:142),{size:62,ink,maxW:VW*.86})}

// ---- WORKHORSES for client work ----
// words rise out of a mask one after another. key = word index/indices painted in the hero colour. Wraps to maxW. Returns bottom y.
function riseText(u,text,x,y,{size=62,fam=F.text,ink=P.ink,key=[],keyCol=P.hero,maxW=VW*.86,step=.08,dur=.55,lh=1.16,align='center'}={}){
 key=[].concat(key);const ws=text.split(' '),sp=size*.25,rows=[[]];const all=textW(text,fam,size),nr=Math.ceil(all/maxW);if(nr>1)maxW=Math.min(maxW,Math.max(all/nr*1.12,...ws.map(w=>textW(w,fam,size)))); // balanced lines, no orphans
 let rw=0,i=0;for(const w of ws){const m=textW(w,fam,size);if(rw&&rw+sp+m>maxW){rows.push([]);rw=0}rows.at(-1).push([w,m,i++]);rw+=(rw?sp:0)+m}
 rows.forEach((r,j)=>{const tot=r.reduce((a,q)=>a+q[1],0)+sp*(r.length-1),yy=y+j*size*lh;let xx=align=='center'?x-tot/2:x;c.save();c.beginPath();c.rect(xx-20,yy-size*1.05,tot+40,size*1.4);c.clip();setF(fam,size);
  for(const[w,m,n]of r){const q=E.oq(sg(u,n*step,n*step+dur));c.fillStyle=key.includes(n)?keyCol:ink;c.fillText(w,xx,yy+(1-q)*size*1.5);xx+=m+sp}c.restore()});return y+(rows.length-1)*size*lh}
// phrase: a full-screen statement (hook, problem, promise). Hero ball can underline the key word at beat `mark`.
function phrase(u,{text='',key=[],size=TALL?150:170,bg:BG=P.base,ink=P.ink,out=null,fam=F.display}={}){bg(BG);const n=Math.max(1,Math.ceil(textW(text,fam,size)/(VW*.84))),lines=n,y=VH/2-(lines-1)*size*.58+size*.36;c.save();if(out!=null){const q=E.ic(sg(u,out,out+.35));c.translate(0,-q*VH*.9)}riseText(u,text,VW/2,y,{size,fam,ink,key,maxW:VW*.84});c.restore()}
// stat: a counter that lands on beat `land`. Short numbers sit in a ring, wide ones over a bar; the hero rides the end. Real numbers only.
// share = how full the ring/bar ends (a % fills to its true value; other numbers fill completely).
function stat(u,{to=100,from=0,dec=0,pre='',post='',line='',bg:BG=P.cool,ink=P.paper,land=1,locale='en-IN',share=post=='%'?to/100:1}={}){bg(BG);
 const fmt=v=>pre+v.toLocaleString(locale,{minimumFractionDigits:dec,maximumFractionDigits:dec})+post,qv=E.oq(sg(Math.floor(u*28)/28,0,land)),q=E.oq(sg(u,0,land)),t=fmt(lp(from,to,qv)),T=fmt(to); // digits step per frame (never smear), the bar moves smoothly
 const R=Math.min(VW,VH)*.42,ring1=textW(T,F.display,400)<R*2*.78*(400/300);let size=ring1?Math.min(TALL?420:430,400*R*1.5/textW(T,F.display,400)):Math.min(TALL?420:460,400*VW*.8/textW(T,F.display,400));
 const pop=1+.1*ring(u-land,5,13),ch=capH(F.display,size,'0'),cy=VH/2-(line?ch*.18:0),hot=1+.5*(1-q)*sg(u,0,.1),track=mix(BG,ink,.14);c.lineCap='butt';let ly;
 if(ring1){c.lineWidth=44;c.strokeStyle=track;c.beginPath();c.arc(VW/2,VH/2,R,0,TAU);c.stroke();c.strokeStyle=P.hero;c.beginPath();c.arc(VW/2,VH/2,R,-PI/2,-PI/2+TAU*q*share*.999);c.stroke();const a=-PI/2+TAU*q*share;ball(VW/2+Math.cos(a)*R,VH/2+Math.sin(a)*R,46*pop,hot,a+PI/2);ly=cy+ch/2+84}
 else{const w=VW*.8,x=VW/2-w/2,y=cy+ch/2+90;c.fillStyle=track;c.beginPath();c.roundRect(x,y-14,w,28,14);c.fill();c.fillStyle=P.hero;c.beginPath();c.roundRect(x,y-14,Math.max(28,w*q*share),28,14);c.fill();ball(x+w*q*share,y,40*pop,hot,0);ly=y+120}
 c.save();c.translate(VW/2,cy);c.scale(pop,pop);setF(F.display,size);c.fillStyle=ink;const dw=textW('0',F.display,size);let W0=0;for(const g of t)W0+=/\d/.test(g)?dw:textW(g,F.display,size);let x=-W0/2;for(const g of t){const w=/\d/.test(g)?dw:textW(g,F.display,size);c.fillText(g,x+(w-textW(g,F.display,size))/2,ch/2);x+=w}c.restore();
 if(line)riseText(u-land*.6,line,VW/2,ly,{size:58,ink,maxW:ring1?R*1.4:VW*.8})}
// logoReveal: hero dot lands and opens like an iris onto the real logo file, spring settle, light sweep. Needs images.<key>.
function logoReveal(u,{logo='logo',line='',bg:BG=P.paper,from=P.base,width=.5}={}){bg(from);const q0=sg(u,0,.4);if(u<.4){ball(VW/2,lp(-120,VH/2,q0*q0),lp(90,70,q0),1.3);return}
 const v=u-.4,op=E.oe(sg(v,0,.55));disc(VW/2,VH/2,70+op*hyp()*1.12,BG);if(v<.12)disc(VW/2,VH/2,70*(1-v/.12),P.hero);const im=IMG[logo];if(!im)return;const w=VW*(TALL?Math.max(width,.72):width),h=w*im.height/im.width,s=lp(.3,1,spr(v-.05,5,10)),y=VH/2-(line?50:0);
 if(v>.05){c.save();c.translate(VW/2,y);c.scale(s,s);c.beginPath();c.arc(0,0,E.oq(sg(v,.05,.7))*Math.hypot(w,h)/2+1,0,TAU);c.clip();c.drawImage(im,-w/2,-h/2,w,h);c.restore()}burst(sg(v,0,.5),VW/2,y,Math.hypot(w,h)/2+120,14,16,P.hero,false);if(line)riseText(v-.5,line,VW/2,y+h/2+110,{size:58})}
// shot: product screenshot/photo in a rounded card, flies in with perspective-like shear, then slow push. Needs images.<key>.
function shot(u,{img,bg:BG=P.soft,width=TALL?.82:.62,x=.5,y=.5,radius=36,tilt=-.05}={}){bg(BG);const im=IMG[img];if(!im)return;const w=VW*width,h=w*im.height/im.width,q=spr(u,4.5,8),k=E.oq(sg(u,0,.6));c.save();c.translate(VW*x,VH*y+(1-q)*VH*.8);c.rotate(tilt+(1-k)*.25);c.transform(1,0,(1-k)*-.35,1,0,0);const s=(1+.02*u)*lp(.8,1,k);c.scale(s,s);
 c.fillStyle=mix(BG,P.ink,.25);c.beginPath();c.roundRect(-w/2+22,-h/2+26,w,h,radius);c.fill();c.beginPath();c.roundRect(-w/2,-h/2,w,h,radius);c.clip();c.drawImage(im,-w/2,-h/2,w,h);c.restore()}
// flood: the hero ball grows from (x,y) to fill the frame - the default way out of a scene. Draw it on top, u 0..0.5
function flood(u,x=VW/2,y=VH/2,r=46,col=P.hero){if(u<=0)return;const q=sg(u,0,.5);disc(lp(x,VW/2,E.ioc(q)),lp(y,VH/2,E.ioc(q)),r+E.ie(q)*hyp()*1.15,col)}
