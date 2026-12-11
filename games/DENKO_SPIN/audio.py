import pyxel as p
from score import BLOCKS, BOUNDS
FX={
26:('g2 c3 e3','p','5','s',5), # jump
27:('c4 g4 c4','p','5','f',4), # attachment
28:('g2 e2 c2','n','6','f',8), # damage
30:('g3 e3 c3 g2','t','6','f',12), # fail
31:('c3 e3 g3 c4 e4 g4','p','5','n',8), # clear
33:('c1 c1 g1 c1 r','n','7','f',8), # explosion
34:('e3 g3 c4 e4','t','4','s',4), # release
35:('g2 c2 g1','n','6','f',5), # wire snap
36:('c2 e2 g2 e2','t','3','n',4), # reel motor
37:('g2 c3 g3','p','5','s',4), # kick swing
38:('c1 g1 c1','n','6','f',5), # kick impact
39:('c1 c1 g1 c1','n','7','f',6), # stomp
40:('e3 g3 e4','p','5','n',5), # catch
41:('c3 e3 g3','t','5','s',6), # throw
42:('g4 e4 c4 g3','n','5','f',4), # glass
43:('c1 r c1','n','3','f',4), # hard land
44:('g3 r g3 r c4','p','5','n',8), # guard warning
45:('c3 e3 g3 c4','p','5','f',5), # heart recovery
}
class Audio:
    def __init__(self):
        self.enabled=True;self.state=-1;self.reel_clock=0;self.block=-1;self.frames=0;self.buffer=0;self.done=False
        self.slots={k:40+i for i,k in enumerate(FX)}
        try:
            for k,args in FX.items():self.sound(self.slots[k],*args)
        except Exception as exc:
            print('DENKO SPIN AUDIO INIT ERROR:',exc);self.enabled=False
    def sound(self,i,notes,tone,vol,fx,speed):
        bank=getattr(p,'sounds',None);snd=bank[i] if bank is not None else p.sound(i)
        snd.set(notes,tone,vol,fx,speed)
    def silence(self):
        if self.enabled:
            try:
                for ch in range(4):p.stop(ch)
            except Exception as exc:print('AUDIO STOP ERROR:',exc)
        self.state=-1;self.reel_clock=0;self.block=-1;self.done=False
    def prepare(self,idx,buf):
        for ch in range(3):self.sound(buf*3+ch,BLOCKS[idx][ch],('p','s','t')[ch],('5','2','5')[ch],'n',15)
    def following(self):
        n=self.block+1
        return n if n<self.last else (self.first if self.loop else -1)
    def launch(self):
        for ch in range(3):p.play(ch,self.buffer*3+ch,loop=False)
        self.frames=0
        n=self.following()
        if n>=0:self.prepare(n,1-self.buffer)
    def begin(self,first,last,loop,state):
        self.silence();self.state=state
        if not self.enabled:return
        self.first=first;self.last=last;self.loop=loop;self.block=first;self.buffer=0
        try:self.prepare(first,0);self.launch()
        except Exception as exc:print('AUDIO MUSIC ERROR:',exc);self.enabled=False
    def music(self,stage=0):
        if self.state!=stage:self.begin(BOUNDS[stage],BOUNDS[stage+1],True,stage)
    def ending(self):self.begin(0,len(BLOCKS),False,5)
    def advance(self):
        if not self.enabled or self.block<0 or self.done:return
        self.frames+=1
        # Sound length is 32*15/120 = 4 seconds = 120 update ticks.
        # Query playback state when available to avoid cutting off the end of a block.
        if self.frames<120:return
        try:
            if self.frames<135 and p.play_pos(0) is not None:return
            n=self.following()
            if n<0:self.done=True;self.block=-1;return
            self.block=n;self.buffer=1-self.buffer;self.launch()
        except Exception as exc:print('AUDIO ADVANCE ERROR:',exc);self.enabled=False
    def effect(self,i):
        if self.enabled and i in self.slots:
            try:p.play(3,self.slots[i])
            except Exception as exc:print('AUDIO SFX ERROR:',exc)
    def tick(self,reeling=False):
        if not reeling:self.reel_clock=0;return
        if self.enabled and self.reel_clock<=0:
            try:
                if p.play_pos(3) is None:self.effect(36)
            except Exception:pass
            self.reel_clock=5
        self.reel_clock-=1
