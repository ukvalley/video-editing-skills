// ray-marched liquid metal, own GL canvas drawn into the 2D comp. Colours come from the palette.
// internal clock runs 16..20 (4 beats): 16 dot -> 16.5 splash -> 17.6 ring -> 18 twist -> 19.3 back to a flat dot
const g5=document.createElement('canvas');
const L5=(()=>{const g=g5.getContext('webgl2',{preserveDrawingBuffer:true,alpha:false});
const vs=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0,1);}`;
const fs=`#version 300 es
precision highp float;uniform vec2 R;uniform float b;uniform vec3 S;uniform vec2 J;uniform vec3 cH,cC,cW,cB;out vec4 o;
#define PI 3.14159265
float cl(float x){return clamp(x,0.,1.);}
float eo(float x){x=cl(x);return x>=1.?1.:1.-pow(2.,-10.*x);}
float io(float x){x=cl(x);return x*x*x*(x*(x*6.-15.)+10.);}
mat2 rot(float a){float s=sin(a),k=cos(a);return mat2(k,-s,s,k);}
float smin(float a,float d,float k){float h=max(k-abs(a-d),0.)/k;return min(a,d)-h*h*h*k/6.;}
vec3 C[7];float Rr[7];vec3 c0;float r0;float mT,mS,tw,met;
void setup(){
 float a=eo((b-16.02)/.7);
 c0=mix(vec3(S.xy,0.),vec3(0),a); r0=mix(S.z,.95,a);
 r0+=.13*exp(-5.*max(b-16.1,0.))*sin(max(b-16.1,0.)*14.);
 float amp=eo((b-16.5)/.55)*(1.-.62*io((b-16.95)/.4))+.75*eo((b-17.)/.5)-1.1*io((b-17.55)/.45);
 amp=max(amp,0.);
 for(int i=0;i<7;i++){float f=float(i);
  float t=(b-16.)*1.15+f*2.399;float y=1.-2.*(f+.5)/7.;float q=sqrt(1.-y*y);
  vec3 d=vec3(cos(t)*q,y,sin(t)*q);d.xy*=rot((b-16.)*.55+.4);
  C[i]=c0+d*amp*vec3(1.75,1.12,1.2);Rr[i]=mix(.3,.37+.19*sin(f*4.1+1.),cl(amp));}
 r0*=1.-.38*cl(amp);
 mT=io((b-17.6)/.42)*(1.-io((b-19.2)/.42));
 mS=io((b-19.3)/.4);
 tw=(b-17.6)*1.5;
 met=eo((b-16.1)/.6)*(1.-io((b-19.45)/.45));
}
float map(vec3 p){
 float d=length(p-c0)-r0;
 if(mT<1.){for(int i=0;i<7;i++)d=smin(d,length(p-C[i])-Rr[i],.62);}
 if(mT>0.){vec3 q=p;q.yz*=rot(.95+.35*sin(tw*.8));q.xz*=rot(tw*.9);
  float a=atan(q.z,q.x);vec2 u=vec2(length(q.xz)-1.22,q.y);
  float k=eo((b-18.)/.35)*.85+.15;
  u*=rot(a*2.+tw*1.6);
  float s=length(vec2(abs(u.x)-.3*k,u.y))-.27; // two twisted strands
  s=smin(s,length(vec2(u.x,abs(u.y)-.3*k))-.2,.18);
  s*=.62;
  d=mix(d,s,mT);}
 if(mS>0.)d=mix(d,length(p)-.5556,mS);
 float pu=0.;for(int i=17;i<20;i++){float x=b-float(i);if(x>0.)pu+=exp(-7.*x);}
 d-=.05*pu*met; 
 d+=.012*met*sin(p.x*7.+b*5.)*sin(p.y*6.-b*4.)*sin(p.z*7.);
 return d;}
vec3 nor(vec3 p){vec2 e=vec2(.0015,-.0015);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
float bx(vec2 u,vec2 s,float f){vec2 q=abs(u)-s;return smoothstep(f,-f,max(q.x,q.y));}
#define PK cB
#define TO cH
#define CO cC
#define BU cW

vec3 env(vec3 d){ d.xz*=rot(b*.22);
 vec3 k=mix(vec3(.012,.008,.02),vec3(.03,.03,.16),smoothstep(-.6,.9,d.y));
 k+=vec3(3.2)*bx(d.xz-vec2(.05,.1),vec2(.42,.2),.05)*step(0.,d.y);
 float a=atan(d.x,d.z);
 k+=PK*2.2*bx(vec2(a+1.15,d.y-.12),vec2(.34,.55),.05);
 k+=CO*3.*bx(vec2(a-1.3,d.y-.05),vec2(.5,.6),.07);
 k+=TO*2.6*bx(vec2(a-2.55,d.y),vec2(.35,.7),.06);
 k+=BU*2.*bx(vec2(a+2.5,d.y+.15),vec2(.4,.35),.05);
 k+=BU*1.5*bx(vec2(a-.1,d.y+.62),vec2(.8,.1),.05);
 return k;}
vec3 back(vec2 u){float r=length(u-vec2(0,-.1));
 vec3 k=mix(cC*.30+.004,cC*.03+.003,smoothstep(0.,1.9,r));
 return k;}
float march(vec3 ro,vec3 rd,int n,float far){float t=0.;for(int i=0;i<n;i++){float d=map(ro+rd*t);if(d<.0012*(1.+t*.2))return t;t+=d*.92;if(t>far)break;}return -1.;}
void main(){setup();
 vec2 u=((gl_FragCoord.xy+J)*2.-R)/min(R.x,R.y);
 float D=7.;vec3 ro=vec3(0,0,D);vec3 rd=normalize(vec3(u*2.,-D));
 vec3 k=back(u);
 // bounding sphere
 float B=dot(ro,rd),q=B*B-dot(ro,ro)+3.3*3.3;
 if(q>0.){float t0=max(-B-sqrt(q),0.);float t=march(ro+rd*t0,rd,90,6.6);
 if(t>0.){vec3 p=ro+rd*(t0+t),n=nor(p),v=-rd,rf=reflect(rd,n);float nv=max(dot(n,v),0.);
  float F=pow(1.-nv,5.);
  float ao=cl(.35+.65*map(p+n*.22)/.22);
  vec3 e=env(rf);float t2=march(p+n*.02,rf,34,4.);
  if(t2>0.){vec3 p2=p+n*.02+rf*t2;vec3 n2=nor(p2);e=env(reflect(rf,n2))*.72*vec3(1.,.82,.86);}
  float th=nv*5.+p.y*1.1+b*.6;
  vec3 film=.74+.26*cos(th+vec3(0.,2.1,4.2));
  vec3 chrome=e*mix(film,vec3(1),F)*mix(.8,1.,ao);
  vec3 L=normalize(vec3(-.5,.9,.6));
  float df=cl(dot(n,L)*.5+.5);
  vec3 flatc=TO;
  vec3 gloss=TO*(.25+.9*df*df)*ao+e*(.05+.6*F);
  vec3 c1=mix(gloss,chrome,smoothstep(.35,1.,met));
  k=mix(flatc,c1,smoothstep(0.,.4,met));
 }}
 k=mix(k,k*(2.51*k+.6)/(k*(2.43*k+.59)+.14)*1.,0.);
 vec3 hi=1.-exp(-k*1.15); vec3 tm=mix(k,hi,smoothstep(.55,1.2,max(k.r,max(k.g,k.b)))*smoothstep(0.,.4,met));
 tm=pow(clamp(tm,0.,1.),vec3(1./2.2));
 float dn=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+b*37.)*43758.5453)-.5;
 o=vec4(tm+dn/200.,1);}`;
const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(x));return x};
const pr=g.createProgram();g.attachShader(pr,sh(g.VERTEX_SHADER,vs));g.attachShader(pr,sh(g.FRAGMENT_SHADER,fs));g.linkProgram(pr);g.useProgram(pr);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);
const l=g.getAttribLocation(pr,'p');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
const uR=g.getUniformLocation(pr,'R'),uB=g.getUniformLocation(pr,'b'),uS=g.getUniformLocation(pr,'S'),uJ=g.getUniformLocation(pr,'J');let n=0;
return(b,w,h,s)=>{if(g5.width!=w||g5.height!=h){g5.width=w;g5.height=h}g.viewport(0,0,w,h);g.uniform2f(uR,w,h);g.uniform1f(uB,b);g.uniform3f(uS,...s);n++;for(const[k,h]of[['cH',P.hero],['cC',P.cool],['cW',P.warm],['cB',P.base]])g.uniform3f(g.getUniformLocation(pr,k),...rgb(h).map(v=>(v/255)**2.2));g.uniform2f(uJ,(n*.7548777)%1-.5,(n*.5698403)%1-.5);g.drawArrays(g.TRIANGLES,0,3)}})();
