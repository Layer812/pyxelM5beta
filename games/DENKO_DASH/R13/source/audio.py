import pyxel as p
# Original 16-bar arcade score. Four phrases per voice, two tempos.
LEAD=(
'c4 e4 g4 a4 g4 e4 d4 e4 f4 a4 c5 a4 g4 f4 e4 d4 e4 g4 b4 c5 b4 g4 e4 g4 d4 f4 a4 g4 f4 d4 g4 r',
'c5 r a4 g4 e4 g4 a4 r f4 g4 a4 c5 d5 c5 a4 f4 g4 b4 d5 b4 a4 g4 e4 d4 e4 g4 c5 r g4 e4 d4 r',
'a4 c5 e5 c5 b4 a4 g4 e4 f4 a4 d5 a4 g4 f4 e4 d4 g4 b4 e5 d5 b4 g4 a4 b4 c5 g4 e4 g4 a4 g4 e4 r',
'f4 a4 c5 d5 c5 a4 f4 a4 e4 g4 b4 c5 b4 g4 e4 g4 d4 f4 a4 c5 b4 a4 g4 f4 e4 g4 c5 g4 e4 d4 c4 r')
CHORDS=('cfeg','cfgc','adec','fegc')
V={'c':('c3','g3','e4','g4'),'f':('f2','c3','a3','c4'),'e':('e3','b3','g3','b3'),'g':('g2','d3','b3','d4'),'a':('a2','e3','c4','e4'),'d':('d3','a3','f3','a3')}
class Audio:
    def __init__(self):
        self.enabled=True;self.state=-1
        try:
            for base,speed in ((0,23),(12,19)):
                for i,phrase in enumerate(LEAD):
                    acc=[];bass=[]
                    for c in CHORDS[i]:
                        r,f,a,b=V[c]
                        acc.extend(('r',a,'r',b,'r',a,b,'r'))
                        bass.extend((r,r,f,r,r,f,r,f))
                    self.sound(base+i,phrase,'p','6','n',speed)
                    self.sound(base+4+i,' '.join(acc),'s','3','n',speed)
                    self.sound(base+8+i,' '.join(bass),'t','5','n',speed)
            self.sound(24,'c2 r g2 r c2 r g2 g2','n','3','f',23)
            self.sound(25,'c2 r g2 r c2 r g2 g2','n','3','f',19)
            for i,notes,tone,vol,fx,speed in (
                (26,'c4 e4 g4 c5','p','6','n',12),
                (27,'g4 c5','p','5','s',7),
                (28,'c3 g2','n','6','f',6),
                (29,'g4 e4 f4 d4 c4','t','5','n',18),
                (30,'g4 e4 c4 g3','p','6','f',12),
                (31,'c4 e4 g4 c5 r g4 c5 e5','p','6','n',18),
                (32,'e4 d#4 d4 r g3 c4','t','5','n',24)):
                self.sound(i,notes,tone,vol,fx,speed)
        except Exception:
            self.enabled=False
    def sound(self,i,notes,tone,vol,fx,speed):
        p.sounds[i].set(notes,tone,vol,fx,speed)
    def music(self,fast=False):
        state=2 if fast else 1
        if not self.enabled or self.state==state:return
        self.state=state;b=12 if fast else 0
        try:
            for ch in range(3):p.play(ch,[b+ch*4+i for i in range(4)],loop=True)
            p.play(3,25 if fast else 24,loop=True)
        except Exception:self.enabled=False
    def silence(self):
        if self.enabled:
            try:
                for ch in range(4):p.stop(ch)
            except Exception:self.enabled=False
        self.state=-1
    def effect(self,i):
        if self.enabled:
            try:p.play(3,i)
            except Exception:self.enabled=False
    def tick(self,fast):
        self.music(fast)
        if self.enabled:
            try:
                if p.play_pos(3) is None:p.play(3,25 if fast else 24,loop=True)
            except Exception:pass
    def saturday(self):
        # Original gentle 8-bar holiday theme; even arpeggios, no drums.
        # 120Hz audio tick, 43 ticks per eighth-note (~84 BPM).
        if not self.enabled:return
        try:
            self.sound(33,'e4 r g4 r a4 g4 e4 r d4 r f4 r g4 r d4 r e4 r g4 r b4 a4 g4 r f4 e4 d4 r c4 r r r','t','4','n',43)
            self.sound(34,'c3 e3 g3 e3 c3 e3 g3 e3 f3 a3 c4 a3 g3 b3 d4 b3 e3 g3 b3 g3 a2 c3 e3 c3 f3 a3 c4 a3 c3 e3 g3 e3','s','2','n',43)
            self.sound(35,'c2 r r r c2 r r r f2 r r r g2 r r r e2 r r r a2 r r r f2 r r r c2 r r r','t','3','f',43)
            self.sound(36,'g4 r e4 r f4 a4 g4 r e4 r g4 r c5 b4 a4 r g4 r e4 r d4 f4 e4 r d4 r c4 r c4 r r r','t','4','n',43)
            self.sound(37,'a2 c3 e3 c3 f3 a3 c4 a3 c3 e3 g3 e3 a2 c3 e3 c3 f3 a3 c4 a3 g3 b3 d4 b3 g3 b3 d4 b3 c3 e3 g3 e3','s','2','n',43)
            self.sound(38,'a2 r r r f2 r r r c2 r r r a2 r r r f2 r r r g2 r r r g2 r r r c2 r r r','t','3','f',43)
            self.state=3
            for ch in range(3):p.play(ch,[33+ch,36+ch],loop=True)
        except Exception:self.enabled=False
