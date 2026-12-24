// signature-motion / compositor: accumulates sub-frames in linear light = true motion blur + antialiasing.
const Q=new URLSearchParams(location.search),W=+Q.get('w'),H=Math.round(W*VH/VW/2)*2,FPS=+(Q.get('fps')||60),SUB=+(Q.get('sub')||20),SHUT=CFG.shutter||.55,ALPHA=!!CFG.alpha;
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const cx=cv.getContext('2d',{alpha:ALPHA});
const out=document.createElement('canvas');out.width=W;out.height=H;document.addEventListener('DOMContentLoaded',()=>document.body.append(out));
const gg=out.getContext('webgl2',{preserveDrawingBuffer:true,alpha:ALPHA,premultipliedAlpha:true,antialias:false});gg.getExtension('EXT_color_buffer_float');gg.getExtension('EXT_float_blend');
const mk=fs=>{const p=gg.createProgram();for(const[t,s]of[[gg.VERTEX_SHADER,`#version 300 es
in vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}`],[gg.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D t;uniform float k;`+fs]]){const x=gg.createShader(t);gg.shaderSource(x,s);gg.compileShader(x);if(!gg.getShaderParameter(x,gg.COMPILE_STATUS))console.error(gg.getShaderInfoLog(x));gg.attachShader(p,x)}gg.bindAttribLocation(p,0,'p');gg.linkProgram(p);return p};
const pA=mk(`void main(){vec4 c=texture(t,v);vec3 s=c.a>0.?c.rgb/c.a:vec3(0);o=vec4(pow(s,vec3(2.2))*c.a,c.a)*k;}`),
 pB=mk(`void main(){vec4 c=texture(t,v);vec3 s=c.a>0.?c.rgb/c.a:vec3(0);o=vec4(pow(clamp(s,0.,1.),vec3(1./2.2)),c.a);}`); // straight alpha out
gg.bindBuffer(gg.ARRAY_BUFFER,gg.createBuffer());gg.bufferData(gg.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gg.STATIC_DRAW);gg.enableVertexAttribArray(0);gg.vertexAttribPointer(0,2,gg.FLOAT,false,0,0);
const tex=()=>{const t=gg.createTexture();gg.bindTexture(gg.TEXTURE_2D,t);for(const[a,b]of[[gg.TEXTURE_MIN_FILTER,gg.NEAREST],[gg.TEXTURE_MAG_FILTER,gg.NEAREST],[gg.TEXTURE_WRAP_S,gg.CLAMP_TO_EDGE],[gg.TEXTURE_WRAP_T,gg.CLAMP_TO_EDGE]])gg.texParameteri(gg.TEXTURE_2D,a,b);return t};
const T0=tex(),T1=tex();gg.texImage2D(gg.TEXTURE_2D,0,gg.RGBA32F,W,H,0,gg.RGBA,gg.FLOAT,null);const fb=gg.createFramebuffer();gg.bindFramebuffer(gg.FRAMEBUFFER,fb);gg.framebufferTexture2D(gg.FRAMEBUFFER,gg.COLOR_ATTACHMENT0,gg.TEXTURE_2D,T1,0);
gg.pixelStorei(gg.UNPACK_FLIP_Y_WEBGL,true);gg.pixelStorei(gg.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
function frame(t,sub=SUB){
 const b0=t/BEAT+1e-6;if((CFG.still||[]).some(([a,z])=>b0>a&&b0<z))sub=Math.min(sub,6); // near-still ranges need fewer samples
 gg.viewport(0,0,W,H);gg.bindFramebuffer(gg.FRAMEBUFFER,fb);gg.clearColor(0,0,0,0);gg.clear(gg.COLOR_BUFFER_BIT);gg.enable(gg.BLEND);gg.blendFunc(gg.ONE,gg.ONE);gg.useProgram(pA);gg.uniform1f(gg.getUniformLocation(pA,'k'),1/sub);
 if(typeof prepare=='function'){prepare(b0)}                    // once per frame: expensive caches (mosaic tiles)
 const cut=(CFG.cuts||[]).find(k=>b0<k&&b0+SHUT/FPS/BEAT>k);     // never blur across a hard cut
 for(let i=0;i<sub;i++){let b=(t+(i+.5)/sub*SHUT/FPS)/BEAT;if(cut)b=Math.min(b,cut-1e-4);
  c=cx;c.setTransform(W/VW,0,0,W/VW,0,0);if(ALPHA)c.clearRect(0,0,VW,VH);draw(b);
  gg.bindTexture(gg.TEXTURE_2D,T0);gg.texImage2D(gg.TEXTURE_2D,0,gg.RGBA,gg.RGBA,gg.UNSIGNED_BYTE,cv);gg.drawArrays(gg.TRIANGLES,0,3)}
 gg.disable(gg.BLEND);gg.bindFramebuffer(gg.FRAMEBUFFER,null);gg.useProgram(pB);gg.bindTexture(gg.TEXTURE_2D,T1);gg.drawArrays(gg.TRIANGLES,0,3)}
const buf=new Uint8Array(W*H*4);
async function boot(){for(const[k,f]of Object.entries(CFG.fonts)){const x=new FontFace(k,`url(/font/${k})`);document.fonts.add(await x.load())}
 for(const k of Object.keys(CFG.images||{})){IMG[k]=new Image();IMG[k].src='/image/'+k;await IMG[k].decode()}}
async function go(ts){await boot();for(const[i,t]of ts){frame(t);gg.readPixels(0,0,W,H,gg.RGBA,gg.UNSIGNED_BYTE,buf);const r=await fetch('/f?s='+Q.get('s')+'&i='+i,{method:'POST',body:buf});if(!r.ok)throw Error('frame '+i)}return ts.length}
