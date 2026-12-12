import pyxel as p
from score import BLOCKS, BOUNDS, STAGE_ORDERS
# Three score voices, five distinct solo excerpts.
STAGE_PARTS=(0,1,2,1,0)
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
        self.order=();self.pos=0;self.seen_play=False;self.blackout_paused=False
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
        self.state=-1;self.reel_clock=0;self.block=-1;self.done=False;self.blackout_paused=False
    def prepare(self,idx,buf,prev_idx=None):
        # Solo excerpts use playback channel 0, keeping the audio clock stable.
        parts=(0,1,2) if self.state==5 else (STAGE_PARTS[self.state],)
        for ch,part in enumerate(parts):
            notes=BLOCKS[idx][part]
            if part==0:
                # One consistent, rounded lead timbre. Soft high-register attacks.
                prev=BLOCKS[prev_idx][0].split()[-1] if prev_idx is not None else 'r'
                vols=''
                for note in notes.split():
                    if note=='r':v=0
                    else:
                        high=int(note[-1])>=4
                        attack=prev!=note
                        v=(2 if attack else 3) if high else (4 if attack else 5)
                        if prev=='r':v=min(v,3)
                    vols+=str(v);prev=note
                self.sound(buf*3+ch,notes,'t',vols,'n',15)
            elif self.state==5:self.sound(buf*3+ch,notes,('p','s','t')[part],('5','2','5')[part],'n',15)
            else:
                # Make the inner voice audible alone; do not alter the score.
                self.sound(buf*3+ch,notes,'t','4' if part==1 else '5','n',15)
    def following_pos(self):
        n=self.pos+1
        return n if n<len(self.order) else (0 if self.loop else -1)
    def launch(self):
        for ch in range(3 if self.state==5 else 1):p.play(ch,self.buffer*3+ch,loop=False)
        self.frames=0;self.seen_play=False
        n=self.following_pos()
        if n>=0:self.prepare(self.order[n],1-self.buffer,self.block)
    def begin(self,order,loop,state):
        self.silence();self.state=state
        if not self.enabled:return
        self.order=order;self.pos=0;self.loop=loop;self.block=order[0];self.buffer=0
        try:self.prepare(self.block,0);self.launch()
        except Exception as exc:print('AUDIO MUSIC ERROR:',exc);self.enabled=False
    def music(self,stage=0):
        if self.state!=stage:self.begin(STAGE_ORDERS[stage],True,stage)
    def ending(self):self.begin(tuple(range(len(BLOCKS))),False,5)
    def blackout_motor(self):
        if self.state!=3 or not self.enabled:return
        try:
            # Low triangular hum, descending in pitch and volume as the motor stops.
            # Dedicated channel 1 and slot 7 leave BGM and SFX independent.
            notes='c2 c2 c2 c2 b1 b1 a1 a1 g1 g1 f1 f1 e1 e1 d1 d1 c1 c1 b0 b0 a0 g0 f0 r'
            self.sound(7,notes,'t','555555444444333322221110','n',12)
            p.play(1,7,loop=False)
        except Exception as exc:print('AUDIO MOTOR ERROR:',exc)
    def blackout_fade(self):
        if self.state!=3 or not self.enabled or self.block<0 or self.blackout_paused:return
        self.blackout_paused=True
        try:
            # Render the next eight notes of the current solo as a 1s decrescendo.
            # Dedicated slot 6 does not collide with double-buffered score slots.
            pos=p.play_pos(0)
            start=min(31,max(0,int(pos[1]))) if pos is not None else min(31,self.frames//4)
            part=STAGE_PARTS[self.state];notes=BLOCKS[self.block][part].split()[start:]
            n=self.following_pos()
            if n>=0:notes+=BLOCKS[self.order[n]][part].split()
            notes=(notes+['r']*8)[:8]
            self.sound(6,' '.join(notes),'t','44332210','n',15)
            p.play(0,6,loop=False)
        except Exception as exc:
            print('AUDIO BLACKOUT FADE ERROR:',exc);p.stop(0)
    def blackout_resume(self):
        if self.enabled and self.state==3:p.stop(1)
        if not self.blackout_paused:return
        self.blackout_paused=False
        if not self.enabled or self.state!=3:return
        try:
            p.stop(0)
            n=self.following_pos()
            if n>=0:
                self.pos=n;self.block=self.order[n];self.buffer=1-self.buffer
                self.prepare(self.block,self.buffer);self.launch()
        except Exception as exc:print('AUDIO BLACKOUT RESUME ERROR:',exc);self.enabled=False
    def advance(self):
        if not self.enabled or self.block<0 or self.done or self.blackout_paused:return
        self.frames+=1
        # Follow the actual sound clock when the runtime reports playback.
        # Frame-count fallback for runtimes without a usable play_pos implementation.
        try:
            playing=p.play_pos(0) is not None
        except Exception:
            playing=False
        if playing:self.seen_play=True;return
        if not self.seen_play and self.frames<120:return
        # Guard against an asynchronous start reporting idle during the first updates.
        if self.frames<2:return
        try:
            n=self.following_pos()
            if n<0:self.done=True;self.block=-1;return
            self.pos=n;self.block=self.order[n];self.buffer=1-self.buffer;self.launch()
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
