import math
import os
import pyxel as p
from assets import SPRITES, FONT_CHARS, FONT_UV
from audio import Audio

ASSET_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

W=H=240
FPS=30
DT=1.0/FPS
SCROLL=43.0
RUN=68.0
GRAVITY=300.0
REACH=166.0
REEL_SPEED=105.0
REEL_MIN=30.0
REEL_TAP=.30
WIRE_LOST_FRAMES=9 # 0.3 seconds at 30 FPS
BELT_SPEED=42.
BELT_SPAN=210.
BELT_RADIUS=10.
BELT_ARC=math.pi*BELT_RADIUS
BELT_LOOP=2*(BELT_SPAN+BELT_ARC)
# First two run forward, then alternating directions; only the lower straight run is attachable.
CEILING_BELTS=((65,55,1),(300,55,1),(535,55,1),(770,55,-1),(1005,55,1),(1240,55,-1),(1475,55,1))
BELT_NODES=4

def ceiling_node(i,t):
    b,j=divmod(i,BELT_NODES)
    left,y,direction=CEILING_BELTS[b]
    q=(j*BELT_LOOP/BELT_NODES+18.+t*BELT_SPEED)%BELT_LOOP
    if q<BELT_SPAN:x=q;dy=0.;active=True
    elif q<BELT_SPAN+BELT_ARC:
        a=(q-BELT_SPAN)/BELT_RADIUS;x=BELT_SPAN+BELT_RADIUS*math.sin(a);dy=BELT_RADIUS*(math.cos(a)-1);active=False
    elif q<2*BELT_SPAN+BELT_ARC:x=2*BELT_SPAN+BELT_ARC-q;dy=-2*BELT_RADIUS;active=False
    else:
        a=(q-2*BELT_SPAN-BELT_ARC)/BELT_RADIUS;x=-BELT_RADIUS*math.sin(a);dy=-BELT_RADIUS*(1+math.cos(a));active=False
    return left+(x if direction>0 else BELT_SPAN-x),y+dy,active

def heart_icon(x,y,full=True,repair=False):
    u=24 if repair else (0 if full else 12)
    p.blt(int(x),int(y),2,u,150,12,12,3)

KICK_TIME=.36
KICK_ACTIVE=.24
# Monster types 0 and 2 hop independently; types 1 and 3 stay on foot.
ENEMY_HOP_HEIGHT=(20.,0.,36.,0.)
ENEMY_HOP_PERIOD=(2.4,1.,3.1,1.)
ENEMY_HOP_DURATION=(.64,0.,.88,0.)
FINISH=1490
BLACKOUT_FINISH=2700
BLACKOUT_FLICKER=18
BLACKOUT_FADE=36
BLACKOUT_FIRST_DURATION=90
BLACKOUT_FIRST_START=3*FPS
BLACKOUT_GAP_MIN=3*FPS
BLACKOUT_GAP_MAX=5*FPS
BLACKOUT_MIN_DURATION=3*FPS
BLACKOUT_MAX_DURATION=7*FPS
# The guard starts throwing at exactly 80 active game seconds.
LIMITS=(80.,)*5
GUARD_WINDUP=.4
BOMB_FUSE=2.
BOMB_RADIUS=38.
DOOR_X=590.
DOOR_STAGES=(0,2)
DOOR_STOP=62.
DOOR_AIM_RANGE=96.
DOOR_AIM_SPEED=200.
RESPAWN_TICKS=4*FPS

STAGE_NAMES=("FACTORY", "CONVEYOR", "REVERSE BELT", "BLACKOUT", "ESCAPE UP")
# x, top, width. Full gaps lead down into the factory machinery.
PLATFORMS=((0,190,165),(236,176,155),(482,190,133),(708,151,151),
           (954,184,155),(1204,155,145),(1446,184,145),(1674,170,250))
# Clearly marked magnetic anchor nodes above each gap and landing.
ANCHORS=((115,62),(207,47),(320,65),(436,48),(553,62),(660,44),
         (790,48),(906,49),(1032,65),(1155,46),(1283,42),(1400,49),
         (1521,62),(1636,46),(1765,54))
# Existing four monster sprites, drone sprites. Per-monster attack phases.
MONSTERS=((328,176,0,0),(565,190,1,1),(805,151,2,0),(1045,184,3,1),
          (1296,155,0,1),(1540,184,2,1),(1762,170,1,0))
DRONES=((378,98),(880,100),(1370,89))
# Extend Area 4 only. Keep every original platform and anchor index unchanged.
BLACKOUT_PLATFORMS=PLATFORMS+((1998,184,155),(2228,155,155),(2450,184,145),(2655,170,210))
BLACKOUT_ANCHORS=ANCHORS+((1870,48),(1980,58),(2090,46),(2200,55),(2310,45),(2420,58),(2530,48),(2640,55),(2750,48))
BLACKOUT_MONSTERS=MONSTERS[::2]+((2075,184,0,0),(2510,184,2,0))
BLACKOUT_DRONES=DRONES[1:]+((2300,100),)
# Area 5: climb the shaft against the rising camera. World Y decreases upwards.
V_TOP_FLOOR=-1605
# (platform index, lower dock, upper dock, travel speed, cycle offset)
V_LIFTS=((6,-455.,-715.,48.,0.),(11,-1095.,-1285.,52.,1.3))
V_LIFT_IDS=(6,11)
# Full sprite envelope, including the rotating pose.
PLAYER_FALL_MARGIN=24.
V_GOAL=V_TOP_FLOOR-20
V_STAIR_LEFT=108.
V_STAIR_RIGHT=150.
V_SCROLL=30.
V_PLATFORMS=((0,190,130),(134,65,100),(6,-65,100),(134,-195,100),
             (6,-325,100),(6,-455,94),(100,-455,90),
             (190,-715,50),(6,-835,94),(140,-965,94),(6,-1095,94),
             (100,-1095,90),(190,-1285,50),(6,-1355,94),(140,-1480,94),(75,V_TOP_FLOOR,150))
V_ANCHORS=((86,70),(155,31),(85,-80),(160,-155),(75,-230),
           (175,-305),(65,-395),(145,-500),(145,-785),
           (65,-885),(175,-925),(65,-1030),(175,-1135),(94,-1185),
           (145,-1350),(65,-1405),(164,-1480),(100,-1570),(126,-1670))
V_MONSTERS=((212,65,0,0),(24,-325,1,1),(212,-965,2,0),(24,-1355,1,1),(150,-1095,1,1))
V_DRONES=((218,-90),(22,-260),(225,-430),(218,-835),(22,-1050),(218,-1280))

def clamp(x,a,b): return max(a,min(b,x))
def sprite(name,x,y,flip=False):
    b,u,v,w,h=SPRITES[name]
    p.blt(int(x),int(y),b,u,v,-w if flip else w,h,3)

def label(x,y,s):
    for ch in s:
        i=FONT_CHARS.find(ch)
        if i>=0:
            u,v=FONT_UV[i];p.blt(int(x),int(y),0,u,v,10,14,3)
        x+=12

def centered(y,s):label((W-len(s)*12)//2,y,s)

def overlap(x,y,a,b,r=18):return abs(x-a)<r and abs(y-b)<r

class Game:
    def __init__(self):
        p.init(W,H,title='DENKO SPIN!',fps=FPS)
        p.images[0].load(0,0,os.path.join(ASSET_DIR,'bank0.png'));p.images[1].load(0,0,os.path.join(ASSET_DIR,'bank1.png'))
        p.images[2].load(0,0,os.path.join(ASSET_DIR,'title.png'))
        self.audio=Audio(); self.mode='title'; self.frame=0; self.stage=0; self.clear_times=[0.]*5
        self.hard=False;self.speed_phase=0;self.edge_input=True
        self.audio.music(0)
        p.mouse(True);p.run(self.update,self.draw)
    def start(self, stage=None):
        self.speed_phase=0
        if stage is not None:self.stage=stage
        self.finish=BLACKOUT_FINISH if self.stage==3 else FINISH
        self.blackout_count=0;self.blackout_tick=-1;self.blackout_hold_ticks=0
        self.blackout_clock=0;self.blackout_next=BLACKOUT_FIRST_START
        self.blackout_first=False;self.blackout_duration=0
        self.blackout_rng=(self.frame+431)%65536
        if self.stage==0:self.clear_times=[0.]*5
        p.images[2].load(0,0,os.path.join(ASSET_DIR,'spin.png'))
        self.mode='play';self.x=40.;self.y=170.;self.vx=RUN;self.vy=0.;self.camera=0.
        self.vertical=self.stage==4;self.cam_y=0.;self.base_pl=V_PLATFORMS if self.vertical else (BLACKOUT_PLATFORMS if self.stage==3 else PLATFORMS);self.base_an=V_ANCHORS if self.vertical else (BLACKOUT_ANCHORS if self.stage==3 else ANCHORS);self.monsters=V_MONSTERS if self.vertical else (BLACKOUT_MONSTERS if self.stage==3 else MONSTERS);self.drones=V_DRONES if self.vertical else (BLACKOUT_DRONES if self.stage==3 else DRONES)
        if self.vertical:self.x=85.;self.vx=0.
        self.t=0.;self.play_ticks=0;self.ground=True;self.hook=None;self.length=0.;self.spin=0.;self.spin_duration=.42
        self.inv=0.;self.hp=3;self.cool=0.;self.message=0.;self.shake=0.;self.stretch=0.
        self.particles=[];self.trail=[];self.dead=set();self.balls=[];self.fired={};self.spins=0
        self.freeze=0;self.stomp_count=0;self.ground_id=0;self.hook_id=None
        self.reel_pulse=0.;self.reeling=False
        self.wire_lost=0;self.snap_fall=False;self.glass_shards=[]
        self.kick=0.;self.facing=1;self.kick_dir=1;self.dead_drones=set();self.kick_count=0
        # Type 1 is the bomb-throwing monster. The exit guard is a distinct
        # monster, placed on the last accessible deck in every area.
        # Extended horizontal course uses the former far-deck enemies.
        if self.vertical:self.monsters+=((205,-1480,3,0),)
        elif self.stage==3:self.monsters+=((self.finish+20,170,3,0),)
        else:self.monsters+=((self.finish+20,184,3,0),)
        self.guard=len(self.monsters)-1
        self.door_closed=self.stage in DOOR_STAGES;self.door_wait=False
        self.enemy_respawn={};self.drone_respawn={}
        self.bombs=[];self.held_bomb=None;self.bomb_cool=0.
        self.timeout=False;self.exit_blocked=False;self.exit_fuse=0.;self.rubble=False
        self.guard_bomb_dropped=False;self.guard_windup=0.;self.guard_origin=None;self.door_supply=0.;self.bomb_kills=0
        self.time_over=False
        self.lift_progress=[v[1] for v in V_LIFTS];self.lift_boarded=[False]*len(V_LIFTS);self.lift_launch=False
        self.platforms,self.anchors,self.quake=self.geometry(0.)
        self.previous_platforms=self.platforms
        self.hearts=[]
        if self.vertical:
            for i in (1,3,8,10,13):
                a=self.base_pl[i];b=self.base_pl[i+1]
                self.hearts.append((120.,(a[1]+b[1])*.5))
        else:
            for i in (0,2,3):
                a=self.base_pl[i];b=self.base_pl[i+1]
                self.hearts.append(((a[0]+a[2]+b[0])*.5,min(a[1],b[1])-25.))
        self.hearts_taken=set()
        self.audio.silence()
        if self.vertical:self.mode="last_intro";self.intro_armed=False
        else:self.audio.music(self.stage)
    def geometry(self,t):
        # All geometry, contact points and wire anchors share one clock.
        rotate=self.stage==3
        if rotate:t=max(0.,t-self.blackout_hold_ticks*DT)
        # Area 2 has stable geometry; only floor belts move.
        qx=qy=0.
        amp=12
        # Rotating factory mechanisms carry horizontal landing decks on
        # their eccentric bearings; anchor bolts rotate with their own gears.
        def orbit(i,anchor=False):
            if not rotate or i==0:return 0.,0.
            a=t*(.85 if i%2 else -.85)+i*1.17
            r=amp if not anchor else amp*1.15
            return r*math.cos(a),r*math.sin(a)
        pl=[];an=[]
        for i,(x,y,w) in enumerate(self.base_pl):
            dx,dy=orbit(i)
            # Area 3: lower the deck spanning the third/fourth ceiling-belt handoff.
            if self.stage==2 and i==3:dy+=49.
            if self.vertical and i in V_LIFT_IDS:y=self.lift_height(V_LIFTS[V_LIFT_IDS.index(i)],t)
            pl.append((x+qx+dx,y+qy+dy,w))
        if self.stage==2:
            self.anchor_active=[]
            for i in range(len(CEILING_BELTS)*BELT_NODES):
                x,y,active=ceiling_node(i,t);an.append((x,y));self.anchor_active.append(active)
        else:
            self.anchor_active=None
            for i,(x,y) in enumerate(self.base_an):
                dx,dy=orbit(i,True);an.append((x+qx+dx,y+qy+dy))
        return pl,an,(qx,qy)
    def blackout_random(self,lo,hi):
        # Local deterministic PRNG; no global random state or new imports.
        self.blackout_rng=(self.blackout_rng*25173+13849)%65536
        return lo+self.blackout_rng%(hi-lo+1)
    def blackout_spawn(self):
        # Reinforcements at every restoration. Reserve existing patrol slots,
        # including dead enemies that can respawn. Never spawn on Denko.
        count=3 if self.blackout_first else 2
        candidates=[]
        for i,(x,y,w) in enumerate(self.platforms):
            bx,by,bw=self.base_pl[i]
            for u in range(18,int(w)-17,24):
                wx=x+u;base_x=bx+u
                if wx<self.camera+12 or wx>min(self.finish+80,self.camera+460):continue
                if abs(wx-self.x)<40 and abs(y-18-self.y)<44:continue
                if any(abs(base_x-ex)<24 and abs(by-ey)<1 for ex,ey,typ,throw in self.monsters):continue
                candidates.append((0 if wx<=self.camera+228 else 1,base_x,by,wx))
        # Visible floors first, then the next approaching floor if needed.
        candidates.sort()
        chosen=[]
        for _,bx,by,wx in candidates:
            if all(abs(wx-v[2])>=24 for v in chosen):chosen.append((bx,by,wx))
            if len(chosen)==count:break
        for j,(bx,by,wx) in enumerate(chosen):
            i=len(self.monsters);typ=(j+self.blackout_count-1)%3
            self.monsters+=((bx,by,typ,int(typ==1)),)
            self.fired[i]=self.t+.8
    def blackout_step(self):
        # Once per real update, including HARD extra physics substeps and hitstop.
        if not self.edge_input:return self.blackout_first
        self.blackout_clock+=1
        if self.blackout_tick<0:
            if self.blackout_clock<self.blackout_next:return False
            self.blackout_first=self.blackout_count==0
            self.blackout_tick=0;self.blackout_count+=1
            self.blackout_duration=BLACKOUT_FIRST_DURATION if self.blackout_first else self.blackout_random(BLACKOUT_MIN_DURATION,BLACKOUT_MAX_DURATION)
            self.audio.blackout_motor()
        else:self.blackout_tick+=1
        if self.blackout_tick==BLACKOUT_FADE:self.audio.blackout_fade()
        if self.blackout_tick>=self.blackout_duration:
            self.blackout_spawn()
            self.blackout_tick=-1;self.blackout_first=False
            self.blackout_next=self.blackout_clock+self.blackout_random(BLACKOUT_GAP_MIN,BLACKOUT_GAP_MAX)
            self.audio.blackout_resume();return False
        return self.blackout_first
    def blackout_light(self):
        if self.stage!=3 or self.blackout_tick<0:return 0
        t=self.blackout_tick
        # 0 = normal; 1 = near-black; 2 = low red emergency lighting.
        if t<BLACKOUT_FLICKER:return 1 if (t//6)%2==1 else 0
        if t<BLACKOUT_FLICKER+12:return 1
        return 2 if ((t-BLACKOUT_FLICKER-12)//12)%2==0 else 1
    def lift_height(self,spec,t):
        i,bottom,top,speed,offset=spec
        span=bottom-top
        q=((t+offset)*speed)%(2*span)
        return bottom-(q if q<=span else 2*span-q)
    def lift_rider(self):
        return self.vertical and self.ground and self.ground_id in V_LIFT_IDS
    def lift_release(self,reel):
        # Release the approach wire to land only when descending above a lift.
        # Never cancel a newly fired upward wire from a grounded rider.
        if not self.vertical or reel or self.hook_id is None or self.ground or self.lift_launch:return
        for j,(i,bottom,top,speed,offset) in enumerate(V_LIFTS):
            x,y,w=self.platforms[i]
            if self.hook[1]<bottom-100 or self.hook[1]>bottom-15:continue
            if x+5<=self.x<=x+w-5 and y-105<=self.y<y-20 and self.y>=top-20:
                self.release();self.vy=max(0.,self.vy);return
    def move_factory(self):
        old=self.platforms;self.platforms,self.anchors,self.quake=self.geometry(self.t)
        self.previous_platforms=old
        if self.ground and self.ground_id is not None:
            i=self.ground_id;self.x+=self.platforms[i][0]-old[i][0];self.y+=self.platforms[i][1]-old[i][1]
            if self.lift_rider():
                j=V_LIFT_IDS.index(i);self.lift_boarded[j]=True
                self.lift_progress[j]=min(self.lift_progress[j],self.platforms[i][1])
        if self.hook_id is not None:
            if not self.anchor_available(self.hook_id):
                # The bolt is now turning around the roller to the hidden return run.
                self.release();self.snap_fall=True;self.audio.effect(35);self.burst(self.x+7,self.y-8,7,6)
            else:self.hook=self.anchors[self.hook_id]
    def anchor_available(self,i):
        return self.anchor_active is None or self.anchor_active[i]
    def belt(self,i):
        if i is None or i==0:return 0.
        if self.stage==1:return -24. if i%2 else 24.
        if self.stage==2:return -28.
        return 0.
    def visible(self,ax,ay):
        return self.camera+5<=ax<=self.camera+235 and self.cam_y+26<=ay<=self.cam_y+212
    def anchor_height_allowed(self,ay,minimum_rise=0.):
        # The vertical stage always requires an upward shot.
        if self.vertical:
            return ay<self.y and ay<=self.y-minimum_rise and (self.hook is None or ay<self.hook[1])
        # Horizontal stages allow high handoffs to lower ceiling steps.
        return self.y-self.cam_y<=H/2 or (ay<self.y and ay<=self.y-minimum_rise)
    def target(self):
        if not self.player_on_screen():return None
        # Prefer forward points horizontally and high points in the shaft.
        best=None;score=1e9
        for i,(ax,ay) in enumerate(self.anchors):
            if i==self.hook_id or not self.anchor_available(i):continue
            dx=ax-self.x;dy=ay-self.y;d=math.sqrt(dx*dx+dy*dy)
            if d>REACH or not self.anchor_height_allowed(ay,0. if self.vertical else 12.) or (not self.vertical and dx< -26) or not self.visible(ax,ay):continue
            if self.vertical:
                # Height first, distance only breaks ties. Never descend to another anchor.
                if best is None or ay<best[1] or (ay==best[1] and d<score):best=(ax,ay);score=d
            else:
                sc=d-dx*.95
                if sc<score:best=(ax,ay);score=sc
        return best
    def touch_target(self):
        if not self.player_on_screen():return None
        best=None;dist=15**2
        highest=self.target() if self.vertical else None
        if self.vertical and highest is None:return None
        for i,(ax,ay) in enumerate(self.anchors):
            if self.vertical and ay!=highest[1]:continue
            if i==self.hook_id or not self.anchor_available(i) or not self.visible(ax,ay):continue
            if not self.anchor_height_allowed(ay) or (ax-self.x)**2+(ay-self.y)**2>REACH**2:continue
            d=(ax-self.camera-p.mouse_x)**2+(ay-self.cam_y-p.mouse_y)**2
            if d<dist:best=(ax,ay);dist=d
        return best
    def player_on_screen(self):
        # Same logical playfield as the wire, excluding HUD and touch controls.
        return self.camera<=self.x<self.camera+W and self.cam_y+24<=self.y<self.cam_y+216
    def outside_for_fail(self):
        if self.y>=self.cam_y+216:
            return self.y-PLAYER_FALL_MARGIN>=self.cam_y+216
        return not self.player_on_screen()
    def fallen(self):
        return self.outside_for_fail() and not self.wire_on_screen()
    def attach(self,a=None):
        # An offscreen player may reel the existing wire, never fire a new one.
        if not self.player_on_screen():return False
        if a is None:a=self.target()
        elif self.vertical:
            highest=self.target()
            if highest is None or a[1]!=highest[1]:return False
        if a is None or not self.anchor_height_allowed(a[1]) or not self.visible(*a):return False
        d=math.sqrt((self.x-a[0])**2+(self.y-a[1])**2)
        if d>REACH:return False
        i=self.anchors.index(a)
        if not self.anchor_available(i):return False
        self.hook=a;self.hook_id=i;self.length=max(30.,d)
        self.lift_launch=self.lift_rider()
        if not self.lift_launch:self.ground=False
        self.spin=0.;self.reel_pulse=0.;self.reeling=False;self.wire_lost=0;self.snap_fall=False;self.burst(*a,10,8);self.audio.effect(27);return True
    def release(self):
        if self.hook is None:return
        self.hook=None;self.hook_id=None;self.lift_launch=False;self.reel_pulse=0.;self.reeling=False;self.wire_lost=0;self.snap_fall=False;self.spin=0.0001;self.spins+=1;self.ground=False
        # Carry tangential velocity, no artificial forward teleport or impulse.
        self.spin_duration=.42
        for a,b,w in self.platforms:
            if b>=self.y+20 and a-20<=self.x+self.vx*.24<=a+w+20:
                t=(-self.vy+math.sqrt(self.vy*self.vy+2*GRAVITY*max(0.,b-20-self.y)))/GRAVITY
                self.spin_duration=clamp(t,.15,.42);break
        self.audio.effect(34)
    def update_wire_loss(self):
        # Count consecutive frames outside the actual clipped playfield.
        # Re-entering the screen or transferring to a visible node resets it.
        if self.hook is None or self.wire_on_screen():
            self.wire_lost=0;return
        self.wire_lost+=1
        if self.wire_lost>=WIRE_LOST_FRAMES:
            self.release()
            self.snap_fall=True;self.audio.effect(35)
            # Broken wire cannot keep supporting an upward-moving player.
            self.vy=max(30.,self.vy)
            self.burst(self.x+7,self.y-8,7,6)
    def burst(self,x,y,color,n=6):
        for j in range(n):
            if len(self.particles)>=28:break
            a=j*6.283/n;self.particles.append([x,y,math.cos(a)*45,math.sin(a)*45,.3,color])
    def heart_pos(self,i):
        x,y=self.hearts[i]
        qx,qy=self.quake
        return x+qx,y+qy+math.sin(self.t*2.5+i*2.)*3.
    def update_hearts(self):
        if self.hp>=3:return
        for i in range(len(self.hearts)):
            if i in self.hearts_taken:continue
            x,y=self.heart_pos(i)
            if overlap(self.x,self.y,x,y,13):
                self.hearts_taken.add(i);self.hp=min(3,self.hp+1)
                self.burst(x,y,14,8);self.audio.effect(45);break
    def hurt(self):
        if self.inv>0:return
        self.hp-=1;self.inv=FPS;self.shake=.16;self.vx*=.55;self.audio.effect(28);self.burst(self.x,self.y,8)
        if self.hp<=0:self.end(False)
    def end(self,won):
        if won:self.clear_times[self.stage]=self.t
        self.mode='clear' if won else 'fail';self.audio.silence();self.audio.effect(31 if won else 30)
    def ending(self):
        self.mode='ending';self.ending_frame=0;self.ending_armed=False
        p.images[2].load(0,0,os.path.join(ASSET_DIR,'reunion.png'));self.audio.ending();self.reunion=False
    def title(self):
        self.mode='title';self.stage=0;p.images[2].load(0,0,os.path.join(ASSET_DIR,'title.png'));self.audio.silence();self.audio.music(0)
    def move_left(self):
        return p.btn(p.KEY_LEFT) or (self.vertical and p.btn(p.MOUSE_BUTTON_LEFT) and p.mouse_y>=216 and p.mouse_x<60)
    def move_right(self):
        return p.btn(p.KEY_RIGHT) or (self.vertical and p.btn(p.MOUSE_BUTTON_LEFT) and p.mouse_y>=216 and p.mouse_x>=180)
    def hanging_kick_mode(self):
        return self.vertical and self.hook is not None and not self.ground
    def inputs(self):
        touch=p.btn(p.MOUSE_BUTTON_LEFT) and p.mouse_y>=216
        tap=self.pressed(p.MOUSE_BUTTON_LEFT) and p.mouse_y>=216
        col=clamp(p.mouse_x//60,0,3)
        kick=self.pressed(p.KEY_A) or (not self.vertical and self.pressed(p.KEY_RIGHT)) or (not self.vertical and tap and col==0)
        if self.hanging_kick_mode():
            kick=kick or self.pressed(p.KEY_LEFT) or self.pressed(p.KEY_RIGHT) or (tap and col in (0,3))
        jump=self.pressed(p.KEY_Z) or self.pressed(p.KEY_SPACE) or (not self.vertical and self.pressed(p.KEY_UP)) or (not self.vertical and tap and col==1)
        wire=self.pressed(p.KEY_X) or (not self.vertical and self.pressed(p.KEY_LEFT)) or (self.vertical and self.pressed(p.KEY_UP)) or (tap and col==(1 if self.vertical else 2))
        # C and the fourth touch button have exactly the same meaning.
        # UP is JUMP in horizontal areas and WIRE in area 5; DOWN reels.
        reel_tap=self.pressed(p.KEY_C) or self.pressed(p.KEY_DOWN) or (tap and col==(2 if self.vertical else 3))
        if reel_tap and self.hook is not None:self.reel_pulse=REEL_TAP
        reel=p.btn(p.KEY_C) or p.btn(p.KEY_DOWN) or (touch and col==(2 if self.vertical else 3)) or self.reel_pulse>0.
        self.reel_pulse=max(0.,self.reel_pulse-DT)
        extend=p.btn(p.KEY_S)
        return kick,jump,wire,reel,extend
    def physics(self,reel,extend):
        self.reeling=bool(reel and self.hook is not None)
        h=DT/3
        for substep in range(3):
            oldy=self.y;oldx=self.x;was_ground=self.ground
            if self.hook:
                ax,ay=self.hook;dx=self.x-ax;dy=self.y-ay;d=max(.01,math.sqrt(dx*dx+dy*dy));nx=dx/d;ny=dy/d
                if reel:
                    # Take up slack immediately; shorten the commanded length.
                    # A powered winch pulls radially without changing tangential speed.
                    self.length=max(REEL_MIN,min(self.length,d)-REEL_SPEED*h)
                    radial=self.vx*nx+self.vy*ny
                    if d>REEL_MIN+2.:
                        desired=-min(REEL_SPEED,(d-REEL_MIN)*5.)
                        correction=clamp(desired-radial,-1500.*h,0.)
                        self.vx+=correction*nx;self.vy+=correction*ny
                elif extend:self.length=min(REACH,self.length+50*h)
                stretch=max(0.,d-self.length)
                # Unilateral damped spring. Slack rope does not push the player.
                radial=self.vx*nx+self.vy*ny
                force=max(0.,stretch*90+radial*8) if stretch>0 else 0.
                force=min(1800.,force)
                drive=130 if p.btn(p.KEY_D) else 72
                if self.vertical:
                    # A fresh press kicks; holding the same direction continues swing thrust.
                    drive=-100. if self.move_left() else (100. if self.move_right() else 0.)
                self.vx+=(drive-force*nx)*h
                self.vy+=(GRAVITY-force*ny)*h
            else:
                goal=100. if p.btn(p.KEY_D) else RUN
                if self.vertical:goal=85. if self.move_right() else (-85. if self.move_left() else 0.)
                if self.door_closed and self.x>=self.door_pos()[0]-DOOR_STOP-.01:goal=0.
                elif self.ground:goal+=self.belt(self.ground_id)
                # Gentle aerial steering preserves launch momentum.
                accel=300. if self.ground else 48.
                self.vx+=clamp(goal-self.vx,-accel*h,accel*h)
                self.vy+=GRAVITY*h
            self.vx=clamp(self.vx,-150,220);self.vy=clamp(self.vy,-245,240)
            self.x+=self.vx*h;self.y+=self.vy*h;self.ground=False
            # One-way platforms; sweep crossing at the player's feet.
            if self.vy>=0:
                for i,(ax,ay,w) in enumerate(self.platforms):
                    prev_y=ay
                    if self.vertical and i in V_LIFT_IDS and substep==0 and not was_ground:
                        prev_y=max(ay,self.previous_platforms[i][1])
                    if ax+2<=self.x<=ax+w-2 and oldy+20<=prev_y+.15 and self.y+20>=ay:
                        self.y=ay-20;impact=self.vy;self.vy=0.;self.ground=True;self.ground_id=i
                        if self.vertical and i in V_LIFT_IDS and self.hook is not None and not self.lift_launch and not reel:
                            for lid,lower,upper,speed,offset in V_LIFTS:
                                if lid==i and lower-100<=self.hook[1]<=lower-15:
                                    self.release();self.ground=True;self.ground_id=i;self.spin=0.;break
                        if not was_ground:
                            self.burst(self.x,ay-2,6,6);self.stretch=.13
                            if impact>120:self.shake=.09;self.audio.effect(43)
                        break
            if not self.ground:self.ground_id=None
            if self.door_closed and self.ground and self.hook is None:
                stop=self.door_pos()[0]-DOOR_STOP
                if oldx<=stop and self.x>=stop:
                    self.x=stop;self.vx=min(0.,self.vx);self.door_wait=True
                elif self.x>=stop:
                    self.vx=min(0.,self.vx);self.door_wait=True
            if self.vertical:
                if self.x<12 or self.x>228:self.x=clamp(self.x,12,228);self.vx=0.
            elif self.x>self.camera+216:self.x=self.camera+216;self.vx=min(self.vx,SCROLL)
            if self.y<self.cam_y+29:self.y=self.cam_y+29;self.vy=max(0.,self.vy)
    def door_pos(self):
        # Door on deck 2, moves with the same geometry as the deck.
        a,y,w=self.platforms[2]
        return a+(DOOR_X-self.base_pl[2][0]),y
    def exit_pos(self):
        return (150.,V_GOAL) if self.vertical else (self.finish+8.,148. if self.stage==3 else 162.)
    def at_stairs(self):
        return self.vertical and self.ground and self.ground_id==len(self.platforms)-1 and V_STAIR_LEFT<=self.x<=V_STAIR_RIGHT and abs(self.y-V_GOAL)<1.
    def stair_release(self,reel):
        # On the roof approach, letting go of REEL lowers Denko onto the landing.
        if self.vertical and not reel and self.hook_id==len(self.anchors)-1 and V_STAIR_LEFT<=self.x<=V_STAIR_RIGHT and V_GOAL-55.<=self.y<V_GOAL-2.:
            self.release();self.vy=max(0.,self.vy)
    def kill_enemy(self,i):
        if i in self.dead:return
        self.dead.add(i)
        if i!=self.guard:self.enemy_respawn[i]=self.play_ticks+RESPAWN_TICKS
        if i==self.guard:
            # Only pre-rubble defeat prevents the scripted seal. Once formed,
            # rubble is independent of the guard and must be blasted open.
            if not self.rubble:
                self.exit_blocked=False;self.guard_windup=0.;self.exit_fuse=0.
        # A defeated door-side bomber still leaves an explosive to use.
        elif self.door_closed and self.monsters[i][2]==1:
            x,y=self.enemy_pos(i)
            if abs(x-self.door_pos()[0])<155:self.spawn_bomb(x,y,0.,-35.)
    def kill_drone(self,i):
        if i not in self.dead_drones:
            self.dead_drones.add(i);self.drone_respawn[i]=self.play_ticks+RESPAWN_TICKS
    def update_respawns(self):
        # Ordinary enemies return; the exit guard stays defeated for this attempt.
        for i in list(self.enemy_respawn):
            if self.play_ticks>=self.enemy_respawn[i]:
                del self.enemy_respawn[i];self.dead.discard(i)
                self.fired[i]=self.t+.45
        for i in list(self.drone_respawn):
            if self.play_ticks>=self.drone_respawn[i]:
                del self.drone_respawn[i];self.dead_drones.discard(i)
    def spawn_bomb(self,x,y,vx,vy):
        if len(self.bombs)>=4:return False
        self.bombs.append([x,y,vx,vy,BOMB_FUSE,False,0.])
        return True
    def throw_bomb(self):
        if self.held_bomb is None:return False
        b=self.held_bomb;self.held_bomb=None
        b[0]=self.x+18*self.facing;b[1]=self.y-5
        if self.door_closed and self.x<self.door_pos()[0]:
            b[0]=min(b[0],self.door_pos()[0]-6)
        b[2]=165.*self.facing;b[3]=-68.;b[4]=BOMB_FUSE;b[5]=True;b[6]=False
        # Near the mandatory glass door, aim the toss at the pane itself.
        # State 2 is a door-directed toss; True is a stationary bomb.
        if self.door_closed:
            dx,dy=self.door_pos()
            if 0.<dx-self.x<=DOOR_AIM_RANGE and dy-105.<=self.y<=dy+8.:
                b[6]=2
        self.bomb_cool=.35;self.bombs.append(b);self.audio.effect(41)
        return True
    def blast(self,x,y,friendly):
        self.burst(x,y,10,12);self.burst(x,y,8,8);self.shake=.22;self.audio.effect(33)
        if self.door_closed:
            dx,dy=self.door_pos()
            if abs(x-dx)<BOMB_RADIUS+8 and dy-90<y<dy+18:
                self.door_closed=False;self.door_wait=False;self.shatter_glass(dx,dy);self.audio.effect(42)
        if self.rubble:
            ex,ey=self.exit_pos()
            if (self.vertical and abs(y-ey)<=BOMB_RADIUS) or (not self.vertical and abs(x-ex)<=BOMB_RADIUS+8 and abs(y-ey)<=BOMB_RADIUS+12):
                self.rubble=False;self.exit_blocked=False;self.burst(ex,ey,9,12)
        if friendly:
            for i in range(len(self.monsters)):
                if i in self.dead:continue
                ex,ey=self.enemy_pos(i)
                if (x-ex)**2+(y-ey)**2<BOMB_RADIUS**2:self.kill_enemy(i);self.bomb_kills+=1
            for i in range(len(self.drones)):
                ex,ey=self.drone_pos(i)
                if (x-ex)**2+(y-ey)**2<BOMB_RADIUS**2:self.kill_drone(i)
        if (x-self.x)**2+(y-self.y)**2<BOMB_RADIUS**2:self.hurt()
    def shatter_glass(self,x,y):
        # Sparse, distinct glinting glass fragments; no additional image bank.
        self.glass_shards=[]
        for i in range(14):
            vx=(i%7-3)*32.+(12. if i%2 else -12.)
            vy=-55.-(i%5)*21.
            self.glass_shards.append([x+(i%3-1)*5,y-12-(i*11)%112,vx,vy,.55+(i%4)*.07,i])
    def update_bombs(self):
        self.bomb_cool=max(0.,self.bomb_cool-DT)
        # Held bombs are inert; each KICK starts a fresh two-second fuse.
        for b in self.bombs[:]:
            oldx,oldy=b[0],b[1];b[4]-=DT
            if b[6]==2:
                if self.door_closed:
                    dx,dy=self.door_pos();tx=dx-5.;ty=dy-28.
                    vx=tx-b[0];vy=ty-b[1];d=math.sqrt(vx*vx+vy*vy)
                    step=DOOR_AIM_SPEED*DT
                    if d<=step:
                        b[0]=tx;b[1]=ty;b[2]=0.;b[3]=0.;b[6]=True
                    else:
                        b[0]+=vx*step/d;b[1]+=vy*step/d
                else:b[6]=False
            if not b[6]:
                b[3]+=GRAVITY*DT;b[0]+=b[2]*DT;b[1]+=b[3]*DT
                if b[3]>=0:
                    for ax,ay,w in self.platforms:
                        if ax<=b[0]<=ax+w and oldy+5<=ay<=b[1]+5:
                            b[1]=ay-5;b[3]=-abs(b[3])*.32;b[2]*=.76
                            if abs(b[3])<12:b[3]=0.
                            break
                if self.door_closed:
                    dx,dy=self.door_pos()
                    if (oldx-dx)*(b[0]-dx)<=0 and dy-90<=b[1]<=dy:
                        b[0]=dx-5 if oldx<dx else dx+5;b[2]=0.;b[3]=0.;b[6]=True
                if self.rubble:
                    ex,ey=self.exit_pos()
                    # A bomb contacting the barrier stays there until its fuse expires.
                    hit=(abs(b[1]-ey)<=12 or (oldy-ey)*(b[1]-ey)<=0) if self.vertical else (abs(b[0]-ex)<=14 or (oldx-ex)*(b[0]-ex)<=0) and abs(b[1]-ey)<=48
                    if hit:
                        if self.vertical:b[1]=ey+6
                        else:b[0]=ex-10
                        b[2]=0.;b[3]=0.;b[6]=True
                if b[5] and not b[6]:
                    for i in range(len(self.monsters)):
                        if i not in self.dead and overlap(*self.enemy_pos(i),b[0],b[1],15):
                            b[2]=0.;b[3]=0.;b[6]=True;break
            if b[4]<=1e-8:
                self.bombs.remove(b);self.blast(b[0],b[1],b[5]);continue
            if not b[5] and self.held_bomb is None and self.bomb_cool<=0 and overlap(self.x,self.y,b[0],b[1],19):
                self.bombs.remove(b);self.held_bomb=b;self.audio.effect(40);continue
        # A mandatory door must never become impossible after a missed bomb.
        # A spare appears near the door once no live bomb remains.
        if self.door_closed and self.held_bomb is None:
            dx,dy=self.door_pos()
            # Remote or already thrown bombs must not starve the door supply.
            usable=any(not b[5] and abs(b[0]-self.x)<85 and abs(b[1]-self.y)<65 for b in self.bombs)
            aimed=any(b[5] and b[6]==2 for b in self.bombs)
            if abs(self.x-dx)<135 and not usable and not aimed:
                self.door_supply+=DT
                if self.door_supply>=1.1:
                    if self.spawn_bomb(min(dx-18,max(dx-85,self.x)),dy-25,0.,0.):self.door_supply=0.
            else:self.door_supply=0.
        else:self.door_supply=0.
    def update_deadline(self):
        # At the boundary start a visible windup; do not consume its first frame.
        if not self.timeout and self.t>=LIMITS[self.stage]:
            self.timeout=True
            if self.guard not in self.dead:
                self.guard_windup=GUARD_WINDUP;self.exit_blocked=True
                self.audio.effect(44)
            return
        if self.guard_windup>0:
            self.guard_windup=max(0.,self.guard_windup-DT)
            if self.guard_windup<=1e-8:
                self.guard_windup=0.;self.guard_origin=self.enemy_pos(self.guard)
                self.guard_bomb_dropped=True;self.exit_fuse=BOMB_FUSE
            return
        if self.exit_fuse>0:
            self.exit_fuse=max(0.,self.exit_fuse-DT)
            if self.exit_fuse<=1e-8:
                self.exit_fuse=0.;self.rubble=True;self.burst(*self.exit_pos(),10,12);self.shake=.22;self.audio.effect(33)
    def check_time_over(self):
        # Let a thrown bomb finish even after the guard has been defeated.
        if self.mode=='play' and self.rubble and self.guard in self.dead and self.held_bomb is None and not any(b[5] for b in self.bombs):
            self.time_over=True;self.end(False)
    def enemy_hop(self,i,t=None):
        typ=self.monsters[i][2]
        duration=ENEMY_HOP_DURATION[typ]
        if not duration:return 0.
        # Different phase per individual, with a grounded rest between jumps.
        phase=((self.t if t is None else t)+i*.73+typ*.39)%ENEMY_HOP_PERIOD[typ]
        if phase>=duration:return 0.
        u=phase/duration
        return 4.*ENEMY_HOP_HEIGHT[typ]*u*(1.-u)
    def enemy_pos(self,i):
        x,y,typ,throw=self.monsters[i]
        offset=math.sin(self.t*(.8+typ*.35)+i)*(4 if i==self.guard and not self.vertical else 16)
        hop=self.enemy_hop(i)
        if self.vertical and i==len(V_MONSTERS)-1:
            px,py,w=self.platforms[V_LIFT_IDS[1]]
            return clamp(x+offset,px+12,px+w-12),py-18-hop
        for j,(px,py,w) in enumerate(self.base_pl):
            if px<=x<=px+w and abs(py-y)<1:
                dx=self.platforms[j][0]-px;dy=self.platforms[j][1]-py
                return clamp(x+offset,px+12,px+w-12)+dx,y+dy-18-hop
        return x+offset,y-18-hop
    def drone_pos(self,i):
        x,y=self.drones[i];return x+math.sin(self.t*1.1+i)*20,y+math.sin(self.t*1.4+i)*13
    def pressed(self,key):
        return self.edge_input and p.btnp(key)
    def update(self):
        self.edge_input=True
        self.audio.advance()
        if self.mode!='play':
            self.step()
            return
        # Invulnerability is one second at the original 30 Hz update rate,
        # independent of HARD and hitstop. Falling never checks this counter.
        self.inv=max(0,self.inv-1)
        self.speed_phase+=13 if self.hard else 10
        while self.speed_phase>=10:
            self.speed_phase-=10
            self.step()
            self.edge_input=False
            if self.mode!='play':break
        self.edge_input=True
    def step(self):
        self.frame+=1
        if self.mode=='title':
            if self.pressed(p.KEY_H) or (self.pressed(p.MOUSE_BUTTON_LEFT) and 174<=p.mouse_x<212 and 183<=p.mouse_y<201):
                self.hard=not self.hard
                return
        if self.mode=='ending':
            self.ending_frame+=1
            if self.ending_frame==190:
                p.images[2].load(0,0,os.path.join(ASSET_DIR,'ending.png'));self.reunion=True
            if not (p.btn(p.KEY_Z) or p.btn(p.KEY_SPACE) or p.btn(p.KEY_UP) or p.btn(p.MOUSE_BUTTON_LEFT)):self.ending_armed=True
            if self.ending_armed and self.ending_frame>=220 and (self.pressed(p.KEY_Z) or self.pressed(p.KEY_SPACE) or self.pressed(p.KEY_UP) or self.pressed(p.MOUSE_BUTTON_LEFT)):
                self.title()
            return
        if self.mode=='last_intro':
            if not (p.btn(p.KEY_Z) or p.btn(p.KEY_SPACE) or p.btn(p.KEY_UP) or p.btn(p.MOUSE_BUTTON_LEFT)):self.intro_armed=True
            if self.intro_armed and (self.pressed(p.KEY_Z) or self.pressed(p.KEY_SPACE) or self.pressed(p.KEY_UP) or self.pressed(p.MOUSE_BUTTON_LEFT)):
                self.mode='play';self.audio.music(self.stage)
            return
        if self.mode!='play':
            if self.pressed(p.KEY_Z) or self.pressed(p.KEY_SPACE) or self.pressed(p.KEY_UP) or self.pressed(p.MOUSE_BUTTON_LEFT):
                if self.mode=='clear' and self.stage==4:self.ending()
                else:self.start(self.stage+1 if self.mode=='clear' else (0 if self.mode=='title' else self.stage))
            return
        if self.pressed(p.KEY_R):self.start();return
        if self.stage==3 and self.blackout_step():
            self.play_ticks+=1;self.t=self.play_ticks/FPS;self.blackout_hold_ticks+=1
            self.update_deadline();return
        if self.freeze>0:
            self.freeze-=1;return
        # Previous enemy heads for relative-motion stomp detection.
        previous_enemy_y=[self.enemy_pos(i)[1] for i in range(len(self.monsters))]
        self.play_ticks+=1;self.t=self.play_ticks/FPS;self.move_factory();self.update_respawns()
        if self.vertical:
            cap=V_GOAL-110.
            for j,(i,bottom,top,speed,offset) in enumerate(V_LIFTS):
                # A waiting shaft remains in view until the rider ascends it.
                # Once the upper dock is reached, the camera resumes its climb.
                if self.lift_progress[j]>top+65:
                    cap=max(cap,self.lift_progress[j]-155.)
                    break
            next_y=max(cap,self.cam_y-V_SCROLL*DT)
            if self.lift_rider():
                y=self.platforms[self.ground_id][1]
                next_y=min(next_y,y-155.)
                self.cam_y=max(y-175.,min(self.cam_y,next_y))
            else:self.cam_y=min(self.cam_y,next_y)
        else:
            cap=self.finish-175.
            if self.door_closed:
                cap=min(cap,self.door_pos()[0]-145.)
                if self.door_wait:cap=min(cap,max(self.camera,self.door_pos()[0]-195.))
            self.camera=min(cap,self.camera+SCROLL*DT)
        # Once both player and anchor leave the playfield, no grace or transfer.
        if self.fallen():
            self.end(False);return
        self.update_deadline()
        self.shake=max(0.,self.shake-DT);self.stretch=max(0.,self.stretch-DT)
        kick,jump,wire,reel,extend=self.inputs()
        self.kick=max(0.,self.kick-DT)
        if self.vertical:
            if self.move_left():self.facing=-1
            elif self.move_right():self.facing=1
            elif not self.hanging_kick_mode() and abs(self.vx)>20:self.facing=1 if self.vx>0 else -1
        else:self.facing=1
        if kick and self.kick<=0.:
            if not self.throw_bomb():
                self.kick=KICK_TIME;self.kick_dir=self.facing;self.audio.effect(37)
        if self.pressed(p.MOUSE_BUTTON_LEFT) and 24<=p.mouse_y<216:
            a=self.touch_target()
            if a is not None:self.attach(a)
        if wire:self.attach()
        if jump and self.hook is not None:self.release()
        elif jump and self.ground:self.vy=-153.;self.ground=False;self.audio.effect(26)
        self.update_wire_loss()
        if self.fallen():
            self.end(False);return
        oldx,oldy,oldvy=self.x,self.y,self.vy
        self.lift_release(reel or wire)
        self.stair_release(reel)
        self.physics(reel,extend)
        if self.spin:
            self.spin+=DT/self.spin_duration
            if self.spin>=1.:self.spin=0.
        # Offscreen recovery requires the existing anchor to remain visible.
        # The nine-frame snap grace is only available to an onscreen player.
        if self.snap_fall and self.ground:
            self.snap_fall=False
        if self.fallen():
            self.end(False);return
        if self.door_closed:
            dx,dy=self.door_pos()
            if self.x>=dx-DOOR_STOP:self.door_wait=True
            if oldx<=dx and self.x>=dx-12:
                self.x=dx-12;self.vx=min(0.,self.vx)
        if self.exit_blocked:
            if not self.vertical and self.x>=self.finish:self.x=self.finish-1.;self.vx=min(0.,self.vx)
        elif not self.door_closed and (self.at_stairs() or (not self.vertical and self.x>=self.finish)):
            self.end(True);return
        if abs(self.vx)>105 or (self.hook and abs(self.vx)>65):
            self.trail.append((self.x,self.y));self.trail=self.trail[-4:]
        elif self.trail:self.trail.pop(0)
        for i,(x,y,typ,throw) in enumerate(self.monsters):
            if i in self.dead:continue
            ex,ey=self.enemy_pos(i)
            if abs(ex-self.x)>190 or abs(ey-self.y)>190:continue
            if typ==1 and abs(ex-self.x)<135 and self.t>=self.fired.get(i,0.):
                if self.spawn_bomb(ex,ey-9, -72. if self.x<ex else 72.,-85.):
                    self.fired[i]=self.t+2.6+i*.11;self.burst(ex,ey,10,3)
            elif throw and abs(ex-self.x)<135 and self.t>=self.fired.get(i,0.):
                if len(self.balls)<2:
                    self.balls.append([ex,ey, -85. if self.x<ex else 85.,clamp((self.y-ey)*.7,-65,65)])
                    self.fired[i]=self.t+1.5+i*.19;self.burst(ex,ey,10,3)
            # Swept feet vs monster head, before side contact. Landing on
            # top wins even if ground collision already clamped vertical speed.
            head=ey-15
            if self.y>oldy and oldy+18<=previous_enemy_y[i]-15+3 and self.y+18>=head and abs(self.x-ex)<15:
                self.kill_enemy(i);self.stomp(ex,head);continue
            if self.kick_hits(ex,ey,oldx):
                self.kill_enemy(i);self.kick_impact(ex,ey);continue
            if overlap(self.x,self.y,ex,ey,15):
                if (self.spin or self.hook) and abs(self.vx)>85:self.kill_enemy(i);self.burst(ex,ey,10,8);self.audio.effect(27)
                else:self.hurt()
        for i in range(len(self.drones)):
            if i in self.dead_drones:continue
            dx,dy=self.drone_pos(i)
            if self.kick_hits(dx,dy,oldx):self.kill_drone(i);self.kick_impact(dx,dy)
            elif overlap(self.x,self.y,dx,dy,12):self.hurt()
        for b in self.balls[:]:
            b[0]+=b[2]*DT;b[1]+=b[3]*DT
            if overlap(self.x,self.y,b[0],b[1],9):self.hurt();self.balls.remove(b)
            elif b[0]<self.camera-15 or b[0]>self.camera+260 or b[1]<self.cam_y+24 or b[1]>self.cam_y+220:self.balls.remove(b)
        self.update_bombs()
        if self.mode=='play':self.update_hearts()
        self.check_time_over()
        if self.mode=='play' and self.fallen():
            self.end(False);return
        for a in self.particles[:]:
            a[0]+=a[2]*DT;a[1]+=a[3]*DT;a[3]+=120*DT;a[4]-=DT
            if a[4]<=0:self.particles.remove(a)
        for a in self.glass_shards[:]:
            a[0]+=a[2]*DT;a[1]+=a[3]*DT;a[3]+=240*DT;a[4]-=DT
            if a[4]<=0:self.glass_shards.remove(a)
        self.audio.tick(self.reeling)
    def wire_on_screen(self):
        if self.hook is None:return False
        ax,ay=self.hook
        return self.camera<=ax<self.camera+W and self.cam_y+24<=ay<self.cam_y+216
    def kick_hits(self,x,y,oldx):
        if self.kick<=KICK_TIME-KICK_ACTIVE:return False
        # Forward-only foot reach, swept across the frame's movement.
        a=(x-oldx)*self.kick_dir;b=(x-self.x)*self.kick_dir
        return min(a,b)<=31 and max(a,b)>=-3 and abs(y-self.y)<=17
    def kick_impact(self,x,y):
        # Keep the wire and launch momentum; brief hitstop, flash and impact dust.
        self.freeze=max(self.freeze,2);self.shake=.12;self.kick_count+=1
        self.burst(x,y,10,8);self.burst(x,y,7,4);self.audio.effect(38)
    def stomp(self,x,head):
        # Brief hitstop, impact ring, squash pose, dust and rebound.
        self.y=head-18;self.vy=-125.;self.vx*=.85;self.ground=False;self.ground_id=None
        self.hook=None;self.hook_id=None;self.reel_pulse=0.;self.reeling=False;self.wire_lost=0;self.snap_fall=False;self.spin=0.;self.kick=0.;self.freeze=2
        self.stretch=.15;self.shake=.20;self.stomp_count+=1
        self.burst(x,head,10,10);self.burst(x,head,7,6);self.audio.effect(39)
    def draw_factory(self,c):
        p.cls(5);p.rect(0,24,240,192,5)
        # Layered steel columns, windows, ventilation pipes; low contrast background.
        off=int(c*.35-self.quake[0])%84
        yo=int(self.cam_y*.35-self.quake[1])%60
        for x in range(-off-84,250,84):
            p.rect(x,25,9,191,1);p.rect(x+2,25,3,191,12)
            p.rect(x+17,41,48,32,1)
            for k in range(4):p.rect(x+20+k*11,44,8,25,12)
            p.line(x+9,87,x+78,148,1);p.line(x+78,87,x+9,148,1)
            p.rect(x+26,151,29,65,1);p.rect(x+29,153,5,63,6)
        for y in range(27-yo,216,60):p.rect(0,y,240,5,1);p.line(0,y,239,y,12)
        # Ceiling belts are continuous loops; return-side bolts cannot be grabbed.
        if self.stage==2:
            for left,yy,direction in CEILING_BELTS:
                lx=int(left-c);rx=int(left+BELT_SPAN-c);by=int(yy-self.cam_y)
                if rx<-12 or lx>252:continue
                p.rect(lx,by-20,int(BELT_SPAN),21,1)
                p.circ(lx,by-10,10,6);p.circ(rx,by-10,10,6)
                p.circb(lx,by-10,8,13);p.circb(rx,by-10,8,13)
                p.line(lx,by,rx,by,7);p.line(lx,by-20,rx,by-20,6)
                phase=int(self.t*BELT_SPEED)%24
                for xx in range(lx+phase if direction>0 else lx+23-phase,rx,24):
                    if 4<xx<236:
                        p.line(xx-direction*4,by-7,xx,by-4,10);p.line(xx,by-4,xx-direction*4,by-1,10)
        # Rails are decorative; bright circular bolts are the attachable nodes.
        for i,(ax,ay) in enumerate(self.anchors):
            x=int(ax-c);ay=int(ay-self.cam_y)
            if -45<x<285 and 12<ay<230:
                if self.stage==3:
                    bx=int(self.base_an[i][0]+self.quake[0]-c);by=int(self.base_an[i][1]+self.quake[1]);r=20
                    p.circb(bx,by,r,6);p.line(bx,by,x,ay,10)
                    ang=(self.t-self.blackout_hold_ticks*DT)*.85*(1 if i%2 else -1)+i*1.17
                    for j in range(4):
                        a=ang+j*1.5708;p.line(bx,by,bx+int(r*math.cos(a)),by+int(r*math.sin(a)),6)
                if self.stage==2:
                    if self.anchor_available(i):
                        p.circ(x,ay,4,1);p.circb(x,ay,4,10);p.pset(x,ay,7)
                    else:p.circ(x,ay,2,13)
                else:
                    p.rect(x-37,ay-6,74,8,6);p.line(x-37,ay-6,x+36,ay-6,7)
                    for k in range(-32,33,16):p.line(x+k,ay-6,x+k+8,ay+1,1)
                    p.circ(x,ay,4,1);p.circb(x,ay,4,10);p.pset(x,ay,7)
        if self.vertical:
            for i,lower,upper,speed,offset in V_LIFTS:
                x,_,w=self.platforms[i]
                top=max(24,int(upper-self.cam_y));bottom=min(215,int(lower-self.cam_y)+12)
                if top<bottom:
                    for xx in (int(x)+2,int(x+w)-3):
                        p.rect(xx,top,3,bottom-top,1);p.line(xx+1,top,xx+1,bottom,6)
                    for yy in (int(upper-self.cam_y),int(lower-self.cam_y)):
                        if 24<=yy<212:p.line(int(x),yy,int(x+w),yy,10)
        for i,(a,y,w) in enumerate(self.platforms):
            x=int(a-c);y=int(y-self.cam_y)
            if x+w<0 or x>=240 or y<12 or y>216:continue
            p.rect(x,y,w,12,1);p.rect(x,y,w,3,7);p.rect(x,y+3,w,6,6)
            if self.vertical and i in V_LIFT_IDS:
                p.rect(x,y,w,12,1);p.rectb(x,y,w,12,10)
                p.line(x+2,y+2,x+w-3,y+2,7)
                for xx in range(x+8,x+int(w)-4,16):
                    p.line(xx-3,y+8,xx,y+4,10);p.line(xx,y+4,xx+3,y+8,10)
                continue
            speed=self.belt(i)
            if speed:
                direction=1 if speed>0 else -1
                phase=int(self.t*speed)%12
                for k in range(phase+3,w-5,12):
                    xx=x+k;tip=xx+direction*3;tail=xx-direction*3
                    p.line(tail,y+3,tip,y+6,10);p.line(tip,y+6,tail,y+9,10)
            else:
                for k in range(0,w,12):
                    p.line(x+k,y+3,x+k+5,y+8,10);p.line(x+k+1,y+3,x+k+6,y+8,10)
            for k in range(12,w,64):
                if y<204:
                    depth=min(216-y-12,28) if self.vertical else 216-y-12
                    p.rect(x+k,y+12,5,depth,1);p.line(x+k+5,y+12,x+k+40,y+12+depth,1)
        gx=int(self.finish-c)
        if self.vertical:
            gy=int(V_TOP_FLOOR-self.cam_y)
            if -10<gy<255:
                # Staircase above the last deck; its first step marks the landing.
                for j in range(8):
                    sx=150+j*8;sy=gy-(j+1)*7
                    p.rect(sx,sy,8,(j+1)*7,1);p.line(sx,sy,sx+7,sy,7)
                p.line(150,gy-23,213,gy-79,6)
                for j in range(4):
                    sx=150+j*16;p.line(sx,gy-7-j*14,sx,gy-23-j*14,6)
                p.line(108,gy-2,149,gy-2,10)
        elif -10<gx<240:
            gy=125 if self.stage==3 else 139
            p.rect(gx,gy,25,45,1);p.rectb(gx,gy,25,45,10);label(gx+1,gy+4,'GO')
        if self.door_closed:
            dx,dy=self.door_pos();x=int(dx-c);y=int(dy-self.cam_y)
            # Transparent-looking 16-color glass: leave the actual scene
            # visible between sparse blue-white reflections (no alpha API).
            if -10<x<250 and y>24:
                p.rectb(x-8,24,17,y-24,12);p.line(x-7,25,x-7,y-1,7)
                p.line(x+7,25,x+7,y-1,6)
                for yy in range(34,y-3,13):
                    p.line(x-5,yy+5,x+5,yy-2,12)
                    p.line(x-5,yy+6,x+5,yy-1,6)
                p.line(x-7,y-3,x+7,y-3,7)
                p.line(x+3,y-24,x+3,y-18,7)
        if self.exit_blocked:
            ex,ey=self.exit_pos();xx=int(ex-c);yy=int(ey-self.cam_y)
            if self.rubble:
                if self.vertical:
                    for k in range(120,210,15):p.rect(k,yy-7+(k%3),14,23,4);p.rectb(k,yy-7+(k%3),14,23,13)
                else:
                    for k in range(4):p.rect(xx-12+(k%2)*7,yy-26+k*12,24,13,4);p.rectb(xx-12+(k%2)*7,yy-26+k*12,24,13,13)
            elif self.exit_fuse>0:
                gx,gy=self.guard_origin
                f=clamp(1.-self.exit_fuse/BOMB_FUSE,0.,1.)
                self.draw_bomb(gx*(1-f)+ex*f-c,gy*(1-f)+ey*f-self.cam_y-18*math.sin(f*math.pi),self.exit_fuse)
        p.rect(0,212,240,4,8)
    def draw_rooftop(self):
        f=self.ending_frame
        p.cls(1);p.rect(0,36,240,110,5);p.circ(201,44,13,10);p.circ(206,39,11,5)
        for i in range(15):
            x=i*17;h=22+(i*19)%39;p.rect(x,150-h,15,h,1)
            for yy in range(153-h,148,8):
                p.rect(x+3,yy,2,2,10 if (i+yy)%3 else 14)
        p.rect(0,170,240,70,1);p.rect(0,168,240,5,13)
        p.rect(0,144,42,24,1);p.rectb(0,144,42,24,6)
        p.line(5,145,34,145,7)
        x=min(141,32+f*1.45)
        sprite('run%d'%((f//3)%8) if f<76 else 'idle0',x-12,128)
        # Small silhouette, including the jump into Denko's arms.
        q=clamp((f-76)/24.,0.,1.)
        cx=int(168-17*q);cy=int(160-17*q-13*math.sin(q*math.pi))
        p.rect(cx-4,cy-3,8,5,0);p.circ(cx-4,cy-1,2,0);p.circ(cx+3,cy-4,3,0)
        p.tri(cx,cy-5,cx+1,cy-9,cx+3,cy-5,0);p.tri(cx+3,cy-5,cx+6,cy-9,cx+6,cy-5,0)
        p.line(cx-5,cy-1,cx-8,cy-4-(f//8)%2,0)
        centered(14,'FOUND YOU!' if f>=76 else 'ROOFTOP')
        if f>=100:p.text(149,118,'MEOW!',7)
    def draw_bomb(self,x,y,fuse,held=False):
        x=int(x);y=int(y);p.circ(x,y,5,1);p.circb(x,y,5,8 if fuse<1. and self.frame%6<3 else 7)
        p.line(x,y-5,x+3,y-9,9)
        if not held:p.pset(x+3,y-9,10 if self.frame%4<2 else 8)
    def draw(self):
        if self.mode=='title':
            p.blt(0,0,2,0,0,240,240)
            p.rect(174,183,38,18,8 if self.hard else 5);p.rectb(174,183,38,18,10 if self.hard else 6)
            p.text(185,190,'HARD',7)
            # Replace the baked key labels without changing the title artwork.
            for y,k in ((79,'A'),(105,'Z'),(133,'X'),(161,'C')):
                p.rect(134,y-8,29,17,5);p.text(137,y-3,k,7)
            p.line(151,79,160,79,7);p.line(156,75,160,79,7);p.line(160,79,156,83,7)
            p.line(156,100,156,109,7);p.line(152,104,156,100,7);p.line(156,100,160,104,7)
            p.line(151,133,160,133,7);p.line(155,129,151,133,7);p.line(151,133,155,137,7)
            p.line(156,156,156,165,7);p.line(152,161,156,165,7);p.line(156,165,160,161,7)
            return
        if self.mode=='ending':
            if self.ending_frame<150:
                self.draw_rooftop();return
            p.blt(0,0,2,0,0,240,240)
            if self.ending_frame<190:return
            # Distant signs shimmer without allocating a fourth image bank.
            # Small signs on building faces, never floating in the sky.
            for i,(x,y,w,col) in enumerate(((144,126,8,14),(158,133,9,12),(193,154,9,10),(221,158,8,14))):
                if (self.ending_frame//(19+i*5)+i)%5:
                    p.line(x,y,x+w-1,y,col);p.pset(x,y+1,col)
                else:p.line(x,y,x+w-1,y,5)
            if self.ending_frame>=220:
                centered(221,'PRESS START')
            return
        if self.mode=='last_intro':
            p.cls(1);centered(12,'LAST STAGE');centered(36,'CONTROLS CHANGE')
            # Direction pad: the same four actions as the vertical touch panel.
            for x,y in ((84,58),(8,99),(84,99),(160,99)):
                p.rect(x,y,72,36,5);p.rectb(x,y,72,36,6)
            label(96,77,'WIRE');label(20,118,'LEFT');label(96,118,'REEL');label(166,118,'RIGHT')
            p.line(120,63,120,73,7);p.line(115,68,120,63,7);p.line(120,63,125,68,7)
            p.line(39,108,49,108,7);p.line(39,108,44,103,7);p.line(39,108,44,113,7)
            p.line(120,104,120,114,7);p.line(115,109,120,114,7);p.line(120,114,125,109,7)
            p.line(191,108,201,108,7);p.line(201,108,196,103,7);p.line(201,108,196,113,7)
            centered(139,'GROUND: MOVE');centered(155,'ON WIRE: KICK');centered(171,'HOLD: SWING')
            centered(192,'PRESS START');centered(213,'UP/Z/SPACE OR TAP')
            return
        c=int(self.camera)+(1 if self.shake and self.frame%2 else 0)
        light=self.blackout_light()
        palette=getattr(p,'pal',None) if light==2 else None
        if palette is not None:
            # Keep silhouettes and wire legible without a white/fullscreen flash.
            colors=(0,0,2,0,2,0,4,8,8,4,8,2,2,2,4,4)
            for src,dst in enumerate(colors):palette(src,dst)
        p.clip(0,24,240,192)
        x=int(self.x-c);y=int(self.y-self.cam_y)
        if light!=1:
            self.draw_factory(c)
            for i,(_,_,typ,throw) in enumerate(self.monsters):
                if i in self.dead:continue
                x,y=self.enemy_pos(i);y-=self.cam_y
                if c-30<x<c+270 and 0<y<245:
                    pose=2 if self.enemy_hop(i)>1 else int(self.t*(4+typ*2)+i)%4
                    sprite('e%d_%d'%(typ,pose),x-c-12,y-18,True)
                    if i==self.guard:
                        p.circb(int(x-c),int(y-22),4,10);p.pset(int(x-c),int(y-22),8)
                        if self.guard_windup>0:self.draw_bomb(x-c+10,y-20,2.)
                    elif typ==1:self.draw_bomb(x-c+10,y-10,3.)
            for i in range(len(self.drones)):
                if i in self.dead_drones:continue
                x,y=self.drone_pos(i);y-=self.cam_y
                if c-20<x<c+260 and 0<y<245:sprite('drone',x-c-12,y-12)
            for i in range(len(self.hearts)):
                if i in self.hearts_taken:continue
                hx,hy=self.heart_pos(i);hx-=c;hy-=self.cam_y
                if -8<hx<248 and 24<hy<216:heart_icon(hx-6,hy-6,True,True)
            for b in self.balls:p.circ(int(b[0]-c),int(b[1]-self.cam_y),4,7);p.circb(int(b[0]-c),int(b[1]-self.cam_y),4,8)
            for b in self.bombs:self.draw_bomb(b[0]-c,b[1]-self.cam_y,b[4])
            if self.held_bomb:self.draw_bomb(self.x-c+11*self.facing,self.y-self.cam_y-12,BOMB_FUSE,True)
            a=self.target()
            if a:p.circb(int(a[0]-c),int(a[1]-self.cam_y),8,7 if self.frame%12<6 else 10)
            for x,y in self.trail:p.circ(int(x-c),int(y-self.cam_y),3,12)
            x=int(self.x-c);y=int(self.y-self.cam_y)
            if self.hook:
                ax,ay=self.hook;ax=int(ax-c);ay=int(ay-self.cam_y);d=math.sqrt((self.x-self.hook[0])**2+(self.y-self.hook[1])**2)
                col=(8 if self.frame%2 else 7) if self.wire_lost else (7 if self.reeling else (10 if d>self.length+12 else 13))
                sag=min(20,max(0,self.length-d)*.6)
                mx=(ax+x)//2;my=(ay+y-8)//2+int(sag)
                p.line(ax,ay,mx,my,col);p.line(mx,my,x+7*self.facing,y-8,col);p.circ(ax,ay,2,7)
            if self.inv==0 or self.frame%4<2:
                if self.kick>0.:
                    elapsed=KICK_TIME-self.kick
                    pose=1 if elapsed<KICK_ACTIVE else (2 if elapsed<.30 else 3)
                    sprite(('kick' if self.ground else 'air')+str(pose),x-20,y-20,self.kick_dir<0)
                elif self.freeze or self.stretch>.08:
                    sprite('jump2',x-16,y-15,self.vertical and self.facing<0);p.line(x-19,y+14,x-9,y+14,10);p.line(x+9,y+14,x+19,y+14,10)
                elif self.spin:
                    i=min(11,int(self.spin*12));p.blt(x-24,y-24,2,(i%5)*48,(i//5)*48,-48 if self.vertical and self.facing<0 else 48,48,3)
                elif self.hook:sprite('jump0',x-16,y-20,self.vertical and self.facing<0)
                elif self.ground:sprite('idle0' if self.door_wait and abs(self.vx)<1. else 'run%d'%(int(self.t*12)%8),x-16,y-20,self.vertical and self.facing<0)
                else:sprite('jump%d'%(0 if self.vy<0 else 2),x-16,y-20,self.vertical and self.facing<0)
            # Edge marker stays in the playfield while the character is offscreen.
            if x<6 and (self.hook is not None or self.snap_fall):
                yy=int(clamp(y,32,207));col=8 if self.wire_lost or self.snap_fall else 10
                p.line(2,yy,9,yy-5,col);p.line(2,yy,9,yy+5,col)
            for a in self.particles:p.pset(int(a[0]-c),int(a[1]-self.cam_y),a[5])
            for gx,gy,vx,vy,life,i in self.glass_shards:
                xx=int(gx-c);yy=int(gy-self.cam_y);a=i+life*17.
                dx=int(4*math.cos(a));dy=int(4*math.sin(a))
                p.line(xx,yy,xx+dx,yy+dy,7 if i%3==0 else 12)
                p.line(xx+dx,yy+dy,xx-dy//2,yy+dx//2,6)
        if palette is not None:palette()
        if light==1:
            # Explicit black field also works on renderers with incomplete pal support.
            p.rect(0,24,240,192,0)
            if self.hook:
                p.line(int(self.hook[0]-c),int(self.hook[1]-self.cam_y),x+7,y-8,1)
                p.circ(int(self.hook[0]-c),int(self.hook[1]-self.cam_y),2,1)
        elif light==2:
            # Emergency lamps, sparse red highlights; HUD remains unaffected.
            if palette is None:
                p.rect(0,24,240,192,0)
                for ax,ay,w in self.platforms:
                    if ax+w>=c and ax<c+240:p.line(int(ax-c),int(ay-self.cam_y),int(ax+w-c),int(ay-self.cam_y),2)
                if self.hook:p.line(int(self.hook[0]-c),int(self.hook[1]-self.cam_y),x+7,y-8,4)
                p.circb(x,y,9,4)
                for i in range(len(self.monsters)):
                    if i not in self.dead:
                        ex,ey=self.enemy_pos(i);p.rectb(int(ex-c)-7,int(ey-self.cam_y)-18,14,18,4)
            for xx in (15,120,225):
                p.rect(xx-5,28,10,4,2);p.rect(xx-3,29,6,2,8)
        if self.mode=='play' and self.blackout_first and self.blackout_tick>=BLACKOUT_FLICKER:
            p.rect(58,102,124,24,0);centered(107,'BLACK OUT')
        p.clip()
        p.rect(0,0,240,24,1);label(3,4,'A%d %02d'%(self.stage+1,max(0,int(LIMITS[self.stage]-self.t+.99))));label(96,4,'%d%%'%clamp(int((170-self.y)*100/(170-V_GOAL)) if self.vertical else int(self.x*100/self.finish),0,100))
        label(142 if self.hard else 154,4,'HARD' if self.hard else 'R38')
        if self.exit_blocked and not self.rubble:label(3,25,'BEAT GUARD')
        for i in range(3):heart_icon(194+i*15,6,i<self.hp)
        if self.vertical:
            if self.hanging_kick_mode():
                buttons=('KICK','WIRE','REEL','KICK')
                active=(self.kick>0. and self.kick_dir<0,self.hook is not None,self.reeling,self.kick>0. and self.kick_dir>0)
            else:
                buttons=('LEFT','WIRE','REEL','RIGHT')
                active=(self.move_left(),self.hook is not None,self.reeling,self.move_right())
        else:
            buttons=('KICK','JUMP','WIRE','REEL')
            active=(self.kick>0.,False,self.hook is not None,self.reeling)
        for i,s in enumerate(buttons):
            p.rect(i*60,216,60,24,8 if active[i] else 1);p.rectb(i*60,216,60,24,7);label(i*60+(60-len(s)*12)//2,221,s)
        if self.t<1.8 and self.mode=='play' and not self.vertical:
            p.rect(6,87,228,50,1);centered(89,STAGE_NAMES[self.stage]);centered(105,'TAP ANCHOR' if self.vertical else 'JUMP TO RELEASE');centered(121,'REEL TO CLIMB')
        if self.mode!='play':
            p.rect(10,77,220,91,1);p.rectb(10,77,220,91,7)
            centered(87,('ALL CLEAR!' if self.stage==4 else 'AREA CLEAR!') if self.mode=='clear' else ('TIME OVER' if self.time_over else 'TRY AGAIN!'));centered(112,'%02d SEC'%int(self.t));centered(141,'NEXT AREA' if self.mode=='clear' and self.stage<4 else ('RETRY' if self.mode=='fail' else 'ENDING'))

if __name__=='__main__':Game()
