import pyxel as p
# Original 16-bar arcade score. Four phrases per voice, two tempos.
LEAD=(
'c3 e3 g3 a3 g3 e3 d3 e3 f3 a3 c4 a3 g3 f3 e3 d3 e3 g3 b3 c4 b3 g3 e3 g3 d3 f3 a3 g3 f3 d3 g3 r',
'c4 r a3 g3 e3 g3 a3 r f3 g3 a3 c4 d4 c4 a3 f3 g3 b3 d4 b3 a3 g3 e3 d3 e3 g3 c4 r g3 e3 d3 r',
'a3 c4 e4 c4 b3 a3 g3 e3 f3 a3 d4 a3 g3 f3 e3 d3 g3 b3 e4 d4 b3 g3 a3 b3 c4 g3 e3 g3 a3 g3 e3 r',
'f3 a3 c4 d4 c4 a3 f3 a3 e3 g3 b3 c4 b3 g3 e3 g3 d3 f3 a3 c4 b3 a3 g3 f3 e3 g3 c4 g3 e3 d3 c3 r')
CHORDS=('cfeg','cfgc','adec','fegc')
V={'c':('c2','g2','e3','g3'),'f':('f1','c2','a2','c3'),'e':('e2','b2','g2','b2'),'g':('g1','d2','b2','d3'),'a':('a1','e2','c3','e3'),'d':('d2','a2','f2','a2')}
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
            self.sound(24,'c1 r g1 r c1 r g1 g1','n','3','f',23)
            self.sound(25,'c1 r g1 r c1 r g1 g1','n','3','f',19)
            for i,notes,tone,vol,fx,speed in (
                (26,'c3 e3 g3 c4','p','6','n',12),
                (27,'g3 c4','p','5','s',7),
                (28,'c2 g1','n','6','f',6),
                (29,'g3 e3 f3 d3 c3','t','5','n',18),
                (30,'g3 e3 c3 g2','p','6','f',12),
                (31,'c3 e3 g3 c4 r g3 c4 e4','p','6','n',18),
                (32,'e3 d#3 d3 r g2 c3','t','5','n',24)):
                self.sound(i,notes,tone,vol,fx,speed)
        except Exception as exc:
            print("DENKO AUDIO INIT ERROR:", exc)
            self.enabled=False
    def sound(self,i,notes,tone,vol,fx,speed):
        bank = getattr(p, "sounds", None)
        snd = bank[i] if bank is not None else p.sound(i)
        snd.set(notes,tone,vol,fx,speed)
    def music(self,fast=False):
        state=2 if fast else 1
        if not self.enabled or self.state==state:return
        self.state=state;b=12 if fast else 0
        try:
            for ch in range(3):p.play(ch,[b+ch*4+i for i in range(4)],loop=True)
            p.play(3,25 if fast else 24,loop=True)
        except Exception as exc:
            print("DENKO AUDIO ERROR:", exc)
            self.enabled=False
    def silence(self):
        if self.enabled:
            try:
                for ch in range(4):p.stop(ch)
            except Exception as exc:
                print("DENKO AUDIO ERROR:", exc)
                self.enabled=False
        self.state=-1
    def effect(self,i):
        if self.enabled:
            try:p.play(3,i)
            except Exception as exc:
                print("DENKO AUDIO ERROR:", exc)
                self.enabled=False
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
            self.sound(33,'e3 r g3 r a3 g3 e3 r d3 r f3 r g3 r d3 r e3 r g3 r b3 a3 g3 r f3 e3 d3 r c3 r r r','t','4','n',43)
            self.sound(34,'c2 e2 g2 e2 c2 e2 g2 e2 f2 a2 c3 a2 g2 b2 d3 b2 e2 g2 b2 g2 a1 c2 e2 c2 f2 a2 c3 a2 c2 e2 g2 e2','s','2','n',43)
            self.sound(35,'c1 r r r c1 r r r f1 r r r g1 r r r e1 r r r a1 r r r f1 r r r c1 r r r','t','3','f',43)
            self.sound(36,'g3 r e3 r f3 a3 g3 r e3 r g3 r c4 b3 a3 r g3 r e3 r d3 f3 e3 r d3 r c3 r c3 r r r','t','4','n',43)
            self.sound(37,'a1 c2 e2 c2 f2 a2 c3 a2 c2 e2 g2 e2 a1 c2 e2 c2 f2 a2 c3 a2 g2 b2 d3 b2 g2 b2 d3 b2 c2 e2 g2 e2','s','2','n',43)
            self.sound(38,'a1 r r r f1 r r r c1 r r r a1 r r r f1 r r r g1 r r r g1 r r r c1 r r r','t','3','f',43)
            self.state=3
            for ch in range(3):p.play(ch,[33+ch,36+ch],loop=True)
        except Exception as exc:
            print("DENKO AUDIO ERROR:", exc)
            self.enabled=False
