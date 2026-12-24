# Score for reel.js. Every number is a beat, the same beat as in the picture. This matches the example timeline: rewrite it with yours.
import sys,os;sys.path.insert(0,os.path.expanduser('~/.claude/skills/signature-motion/scripts'))
from synth import Score
s=Score('config.json',key=62)
# 0-4 bounceWord: rising notes on the landings, wind up, launch, flood
for b,d,p in((.5,0,-.5),(1,2,-.25),(1.5,3,-.05),(2,5,.1)):s.bounce(b,d,p)
s.pop(2.05,7,.3);s.pop(2.21,8,.5);s.press(2.95);s.launch(3.5);s.whoosh(3.15,4.1,'in')
# 4-12 quilt -> landscape
s.groove(4,12,['vi','IV']);s.boom(4,.55,.9);s.pops(4.05,4.9,14)
for k in(5,6,7):
    for i in range(6):s.click(k+.03+i*.045,.55-.06*i,(-1)**i*.6)
s.whoosh(6.95,8.05,'by',.7)
for b,d,p in((8,5,0),(9,7,.35),(10,6,0),(11,8,-.35)):s.bounce(b,d,p,.8)
s.launch(11.5);s.whoosh(11.4,12,'in',.6)
# 12-16 words, then silence
for b in(12,12.5,13,14):s.kick(b)
s.squash(12.5);s.stretch(13.08);s.arp(14,15,div=12,g=.36);s.clap(13);s.clap(14);s.thud(15);s.silence(15.32,16)
# 16-20 drop
s.drop(16);s.groove(16,20,['vi'],3);s.bubbles(16.5,17.7);s.whoosh(17.45,18.1,'in',.7);s.whoosh(19.15,20,'out',.7)
s.melody([(16,7),(16.5,8),(17,9),(17.5,8),(18,7),(18.5,6),(19,10),(19.5,9)])
# 20-24 runner: a footstep every half beat, none while airborne
s.groove(20,24,['IV'],1)
for i in range(3):s.pop(20.02+i*.11,5+i)
for b in(20.5,21,21.5,23,23.5):s.step(b,(-1)**int(b*2)*.25)
s.launch(21.98);s.thud(22.95,.95)
# 23.35-27 pull-back, dots, implosion
s.whoosh(23.35,25.2,'out',1);s.pad(24,26,'ii');s.pad(26,26.9,'V');s.arp(24,26);s.kick(24);s.kick(25);s.pops(25.25,25.8,20);s.roll(25.75,26.7);s.riser(25.8,26.95,.2)
# 27-32 sign-off
s.finale(27);s.bounce(27.5,8,.4);s.bounce(27.9,10,.6,.65);s.thud(30.12,.6,.5);s.note(30.12,10,.5,.5);s.pop(30.95,12,.5,.2)
s.write('../work/score.wav')
