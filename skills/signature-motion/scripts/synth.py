"""signature-motion score toolkit: original music + sound design, synthesised, locked to beats. Needs numpy, scipy, ffmpeg.

    from synth import Score
    s = Score('config.json', key=62)            # reads bpm + beats; key = MIDI root (62 = D)
    s.groove(4, 8, ['vi','IV'])                 # music from beat 4 to 8, one chord per bar
    s.bounce(0.5, 0)                            # hero lands: thud + tuned note (scale degree 0)
    s.silence(15.32, 16)                        # dead stop before the drop
    s.write('../work/score.wav')                # mastered to -14 LUFS, prints a loudness map per bar
All event times are in beats, the same numbers as reel.js.  pan: -1 left .. 1 right
"""
import json,subprocess,re,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000
T=lambda d:np.arange(int(d*SR))/SR
m2f=lambda m:440*2**((m-69)/12)
def filt(x,f,t,o=2):return sosfilt(butter(o,np.array(f)/(SR/2),t,output='sos'),x,axis=0)
def fade(x,ms=4):
    n=min(len(x),int(ms*SR/1000));x[-n:]*=np.linspace(1,0,n);return x
def saw(f,t,h=18):return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,h) if f*k<17000)
def env(t,a,d):return np.minimum(t/a,1)*np.exp(-t/d)
def chirp(f0,f1,d,dec=.4,curve=1):
    t=T(d);f=f0*(f1/f0)**((t/d)**curve);return fade(np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.003,d*dec))
CH={'I':(0,4,7,14),'ii':(2,5,9,12),'iii':(4,7,11,14),'IV':(5,9,12,16),'V':(7,11,14,19),'vi':(9,12,16,19),'Isus':(0,5,7,14),
    'i':(0,3,7,14),'iv':(5,8,12,15),'v':(7,10,14,17),'VI':(8,12,15,19),'VII':(10,14,17,20),'III':(3,7,10,14)}
class Score:
    def __init__(s,cfg='config.json',key=62,scale='major',seed=4):
        c=json.load(open(cfg));s.bpm,s.beats=c['bpm'],c['beats'];s.B=60/s.bpm;s.N=round(s.beats*s.B*SR);s.key=key;s.minor=scale=='minor'
        s.sc=[0,3,5,7,10] if s.minor else [0,2,4,7,9];s.rng=np.random.default_rng(seed);s.kicks=[];s.gates=[]
        s.bus={k:np.zeros((s.N+SR*3,2)) for k in('drum','bass','mus','fx','verb')}
    def add(s,bus,x,beat,g=1,pan=0,send=0):
        i=round(beat*s.B*SR);x=x[:,None] if x.ndim==1 else x
        if x.shape[1]==1:x=np.hstack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)])*1.2
        if i<0:x=x[-i:];i=0
        n=min(len(x),s.N+SR*3-i)
        if n<=0:return
        s.bus[bus][i:i+n]+=x[:n]*g
        if send:s.bus['verb'][i:i+n]+=x[:n]*g*send
    def deg(s,d,o=0):return s.key+12*(d//5+o)+s.sc[d%5]              # pentatonic degree -> midi: any two sound good together
    def noise(s,d,ch=1):return s.rng.standard_normal((int(d*SR),ch)) if ch>1 else s.rng.standard_normal(int(d*SR))
    # ---- instruments (raw sounds) ----
    def _kick(s):
        t=T(.38);f=46+150*np.exp(-t*34);return np.tanh(1.7*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8.5))+.25*filt(s.noise(.38),4000,'high')*np.exp(-t*300)
    def _clap(s):
        t=T(.25);e=sum(np.where(t>o,np.exp(-(t-o)*(130 if o<.025 else 20)),0) for o in(0,.011,.022,.03));return filt(s.noise(.25),[900,5200],'band')*e*.8
    def _hat(s,d=.03):
        t=T(d*5);return filt(s.noise(d*5)[:len(t)],8200,'high')*np.exp(-t/d)*.5
    def _bass(s,m,d):
        t=T(d);f=m2f(m);x=np.sin(2*np.pi*f*t)+.5*saw(f,t,14)*np.exp(-t*9)+.25*saw(f*2.003,t,8)*np.exp(-t*14);return fade(np.tanh(1.4*x)*np.minimum(t/.004,1)*np.exp(-t*1.4),12)
    def _reese(s,m,d):
        t=T(d);x=sum(saw(m2f(m+q),t+abs(q),20) for q in(-.18,0,.17))/2;lo=filt(x,300,'low');hi=filt(x,[300,2400],'band')
        return fade(np.tanh(1.3*(lo+hi*(.5+.5*np.sin(2*np.pi*t/(s.B/2)-1.2))))*np.minimum(t/.005,1),14)
    def _pluck(s,m,d=.5,br=1):
        t=T(d);f=m2f(m);return fade(np.sin(2*np.pi*f*t+br*2.2*np.exp(-t*22)*np.sin(2*np.pi*f*3*t))*env(t,.002,d*.3)+.3*np.sin(2*np.pi*f*2*t)*env(t,.002,d*.12))
    def _stab(s,ms,d,cut=1):
        t=T(d);o=np.stack([sum(saw(m2f(m+(c-.5)*.16),t+.13*m*(c+1),12) for m in ms) for c in(0,1)],1);return filt(o,2600*cut,'low')*env(t,.004,d*.42)[:,None]/len(ms)
    def _pad(s,ms,d):
        t=T(d);o=np.stack([sum(saw(m2f(m+q*(1+c*.5)),t+.21*m*(c+1)+abs(q),9) for m in ms for q in(-.07,.05)) for c in(0,1)],1);a=np.minimum(t/.05,1)*np.minimum((d-t)/.05,1);return filt(o,1900,'low')*a[:,None]/len(ms)/2
    def _whoosh(s,d,f0,f1,peak):
        t=T(d);n=s.noise(d,2)[:len(t)];o=np.zeros_like(n);k=48
        for i in range(k):
            a,b=int(i*len(t)/k),int((i+1)*len(t)/k);p=max(0,a-2400);fc=f0*(f1/f0)**((i+.5)/k);o[a:b]=filt(n[p:b],[fc*.6,min(fc*1.7,20000)],'band')[a-p:]
        x=t/d;return o*np.where(x<peak,(x/peak)**2.2,((1-x)/(1-peak)).clip(0)**1.6)[:,None]
    def _crash(s,d=1.8):
        t=T(d);return filt(s.noise(d,2)[:len(t)],4500,'high')*np.exp(-t*3.2)[:,None]
    # ---- SFX, named by what the picture does ----
    def thud(s,b,g=.8,pan=0):s.add('fx',chirp(210,62,.16,.35),b,g,pan)
    def bounce(s,b,d=0,pan=0,g=.75):                                  # hero lands: weight + a melody note; use rising degrees across a run of bounces
        s.thud(b,g,pan);s.add('mus',s._pluck(s.deg(d),.8,1.3),b,g,pan,.38);s.add('mus',s._pluck(s.deg(d,1),.4),b,g*.3,pan,.4)
    def pop(s,b,d=5,pan=0,g=.45):m=s.deg(d);s.add('fx',chirp(m2f(m)*.6,m2f(m)*1.25,.07,.5),b,g,pan,.15)
    def pops(s,b0,b1,n=12,g=.22):                                     # many small things appearing (tiles, dots, icons)
        for i in range(n):s.pop(b0+(b1-b0)*i/n,i%8,np.sin(i*2.4)*.85,g)
    def whoosh(s,b0,b1,kind='in',g=.9):                               # in: rises into b1 (push, flood) | out: falls away (pull-back) | by: passes
        a={'in':(300,6500,.88),'out':(4500,260,.4),'by':(500,3000,.5)}[kind];s.add('fx',s._whoosh((b1-b0)*s.B,*a),b0,g)
    def riser(s,b0,b1,g=.25):s.add('fx',chirp(180,1600,(b1-b0)*s.B,2,1.4),b0,g);s.whoosh(b0,b1,'in',g*3)
    def boom(s,b,g=.9,d=1.8):
        t=T(d);s.add('fx',fade(np.tanh(2*np.sin(2*np.pi*np.cumsum(37+110*np.exp(-t*16))/SR)*np.exp(-t*2.6)),60),b,g)
    def crash(s,b,g=.32):s.add('drum',s._crash(),b,g)
    def squash(s,b,g=.55):s.add('fx',chirp(420,95,.22,.7),b,g);s.boom(b,g*1.3,.5)
    def launch(s,b,g=.34):s.add('fx',chirp(170,1500,.24,1.2,.8),b,g)
    def press(s,b,g=.3):s.add('fx',chirp(520,170,.24,.9),b,g)         # anticipation: something winds up
    def stretch(s,b,g=.42):                                           # same spring as acts.js stretch()
        t=T(s.B*.8);w=np.cumsum(110*2**(2*(1-np.exp(-6.6*t/s.B)*np.cos(9.5*t/s.B))))/SR;s.add('fx',fade(np.tanh(1.5*(np.sin(2*np.pi*w)+.4*np.sin(4*np.pi*w)))*np.exp(-t*4),20),b,g)
    def click(s,b,g=.55,pan=0):t=T(.03);s.add('fx',filt(s.noise(.03)[:len(t)],[1800,6000],'band')*np.exp(-t*190),b,g,pan)
    def step(s,b,pan=0,g=.7):t=T(.05);s.add('fx',filt(s.noise(.05)[:len(t)],[500,2600],'band')*np.exp(-t*90),b,g,pan);s.thud(b,g*.45,pan)
    def bubbles(s,b0,b1,n=16,g=.3):
        for i in range(n):s.add('fx',chirp(s.rng.uniform(260,520),s.rng.uniform(900,1900),s.rng.uniform(.05,.11),.6),b0+(b1-b0)*i/n+s.rng.uniform(0,.04),g,s.rng.uniform(-.9,.9),.25)
    def ticks(s,b0,b1,n=16,g=.3):                                     # counter: fast then slowing, like an ease-out
        for i in range(n):s.click(b0+(b1-b0)*(1-(1-i/n)**.45),g*(.5+.5*i/n),np.sin(i)*.3)
    def note(s,b,d,g=.45,pan=0,length=.4):s.add('mus',s._pluck(s.deg(d),length,1.4),b,g,pan,.35)
    def melody(s,items,g=.5):                                         # [(beat,degree),...]
        for b,d in items:s.note(b,d,g)
    def arp(s,b0,b1,degs=(0,2,3,5),div=8,g=.28):
        for i in range(round((b1-b0)*div)):s.note(b0+i/div,degs[i%len(degs)]+5*((i//len(degs))%2),g,np.sin(i*1.9)*.7,.25)
    def wav(s,path,b,g=.7,pan=0,send=0):                            # a real recorded sound (assets/sfx/*.wav, foley) placed on a beat
        r=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout;s.add('fx',np.frombuffer(r,np.float32).reshape(-1,2).astype(float),b,g,pan,send)
    # ---- music ----
    def kick(s,b,g=.85):s.kicks.append(b);s.add('drum',s._kick(),b,g)
    def clap(s,b,g=.62):s.add('drum',s._clap(),b,g,0,.12)
    def hat(s,b,g=.45,d=.03,pan=.15):s.add('drum',s._hat(d),b,g,pan)
    def roll(s,b0,b1,g=.45):
        n=round((b1-b0)*12)
        for i in range(n):s.add('drum',s._clap(),b0+i/12,g*(.2+.8*i/n))
    def chord(s,name,o=0):return [s.key+x-(12 if x>=9 else 0)+12*o for x in CH[name]]
    def root(s,name):r=s.key-24+CH[name][0];return r-12 if r>s.key-24+6 else r
    def groove(s,b0,b1,chords,energy=2):
        """energy 1 = light (hats, bass, stabs) · 2 = full four-on-the-floor · 3 = drop (reese bass, pads, wide)"""
        for k in range(int(np.ceil((b1-b0)/4))):
            o=b0+4*k;n=chords[k%len(chords)];ch,r=s.chord(n),s.root(n);ok=lambda x:o+x<b1-1e-6
            for b in range(4):
                if not ok(b):break
                if energy>=2 or b%2==0:s.kick(o+b,.6 if energy==1 else .85 if energy==2 else .95)
                s.hat(o+b+.5,.55,.05)
                if energy>=2:
                    for q in(.25,.75):s.hat(o+b+q,.32,.018,-.25)
                if b%2 and energy>=2:s.clap(o+b,.62 if energy==2 else .8)
            if energy==3:
                for q,i,d in((0,0,.72),(.75,0,.2),(1,3,.45),(1.5,7,.4),(2,0,.72),(2.75,0,.2),(3,5,.4)):
                    if ok(q):s.add('bass',s._reese(r+i,d*s.B),o+q,.62)
                s.add('mus',s._pad(ch,min(4,b1-o)*s.B),o,.62,0,.3)
            else:
                for q,i,d in((0,0,.3),(.75,0,.18),(1.5,12,.16),(2,0,.3),(2.75,7,.18),(3.5,12,.18)):
                    if ok(q):s.add('bass',s._bass(r+i,d),o+q,.6)
            for q in(0,.75,1.5,2.5,3.25):
                if ok(q):s.add('mus',s._stab(ch,.3,1+.12*q),o+q,.34,0,.22)
    def pad(s,b0,b1,name,g=.6):s.add('mus',s._pad(s.chord(name),(b1-b0)*s.B),b0,g,0,.35)
    def drop(s,b):s.boom(b,1,2.2);s.crash(b,.34)
    def finale(s,b,name='I'):                                         # last hit: boom + crash + big ringing chord
        s.boom(b,.95,2.4);s.crash(b);s.kick(b);ch=s.chord(name);s.add('mus',s._stab([ch[0]-12]+ch+[ch[0]+12],2.6,1.5),b,.75,0,.45);s.add('bass',s._bass(s.root(name)+12,1.4),b,.6)
        for i in range(6):s.note(b+.08+i*.06,i,.32,-.5+i*.2,.5)
    def silence(s,b0,b1):s.gates.append((b0,b1))
    # ---- mix + master ----
    def write(s,out,lufs=-14):
        n=s.N+SR*3;t=np.arange(n)/SR;duck=np.ones(n)
        for k in s.kicks:
            u=t-k*s.B;m=(u>=0)&(u<.4);duck[m]=np.minimum(duck[m],1-.72*np.exp(-u[m]*11))
        ir=s.noise(1.5,2)*np.exp(-T(1.5)*4.2)[:,None];ir=filt(filt(ir,350,'high'),7500,'low');ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(s.bus['verb'][:,c],ir[:,c])[:n] for c in(0,1)],1)
        x=filt((s.bus['mus']*.8+wet*.55)*duck[:,None]+s.bus['bass']*(duck**.8)[:,None]*.75+s.bus['drum']*.8,28,'high')+s.bus['fx']*.85
        for a,b in s.gates:
            i,j,f=round(a*s.B*SR),round(b*s.B*SR),min(int(.05*SR),max(0,len(x)-round(a*s.B*SR)));x[i:i+f]*=np.linspace(1,0,f)[:,None];x[i+f:j]=0
        x=x[:s.N];f=int(.25*SR);x[-f:]*=np.linspace(1,0,f)[:,None]**2;x/=np.abs(x).max();x=np.tanh(x*1.5)/np.tanh(1.5)*.9;raw=out+'.raw.wav';wavfile.write(raw,SR,(x*32767).astype(np.int16))
        meas=lambda p:re.findall(r'(I|Peak):\s+(-?[\d.]+)',subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr)
        I=float(dict(meas(raw))['I']);subprocess.run(['ffmpeg','-y','-v','error','-i',raw,'-af',f'volume={lufs-I}dB,alimiter=limit=0.8:level=false','-ar',str(SR),out],check=True)
        import os;os.remove(raw);r=[20*np.log10(np.sqrt((x[round(k*4*s.B*SR):round((k*4+4)*s.B*SR)]**2).mean())+1e-9) for k in range(int(np.ceil(s.beats/4)))]
        pb=[20*np.log10(np.sqrt((x[round(k*s.B*SR):round((k+1)*s.B*SR)]**2).mean())+1e-9) for k in range(int(s.beats))];print('per beat',' '.join(f'{k}:{max(v,-60):.0f}' for k,v in enumerate(pb)))
        print('bar energy dB',[round(float(v),1) for v in r],'| master',dict(meas(out)))
