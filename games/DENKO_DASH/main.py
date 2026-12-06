import pyxel as p
import time
import os
from assets import SPRITES, FONT_CHARS, FONT_UV
from audio import Audio

# Source-tree layout; packaged releases keep their original layout.
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

W, H = 240, 240
GROUND = 198
TOUCH_COL = W // 4
BRAKE_SPEED = 48.0
GOAL = 6900
FPS = 30
CHAR_KEY = 3
KICK_TIME = 0.5
POWER_TIME = 4.0
POWER_MULT = 1.5
DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")
LIMITS = (80, 75, 70, 65, 60)
AGGRESSION = (1.0, 1.12, 1.24, 1.36, 1.50)
TOTAL_LIMIT = sum(LIMITS)
START_KEYS = (p.KEY_SPACE, p.KEY_Z, p.KEY_X, p.KEY_C, p.KEY_UP, p.KEY_DOWN, p.KEY_RIGHT, p.KEY_LEFT, p.MOUSE_BUTTON_LEFT)
# Independent enemy windups, two reusable projectile slots.
ENEMY_KICK_START = .36
ENEMY_KICK_END = .52
ENEMY_THROW_MIN = .22
ENEMY_THROW_MAX = .90
SLIDE_TIME = .65
SLIDE_START_FACTOR = 1.0
SLIDE_END_FACTOR = .375
SLIDE_DECEL_TIME = SLIDE_TIME * 4 / 7
HOLE_WIDTHS = (48, 60, 72)
BALL_SPEED = 105.0

def slide_integral(remaining):
    # Integral of speed multiplier over remaining slide time.
    # First 3/7 at running speed (120 px/s), then a linear drop to 45 px/s.
    r = min(remaining, SLIDE_DECEL_TIME)
    return (SLIDE_END_FACTOR * r + (SLIDE_START_FACTOR - SLIDE_END_FACTOR) * r * r / (2 * SLIDE_DECEL_TIME)
            + SLIDE_START_FACTOR * max(0.0, remaining - SLIDE_DECEL_TIME))

def kick_frame(remaining):
    elapsed = KICK_TIME - remaining
    # Frame 1 is the extended foot in both ground and air sets.
    if elapsed < 0.08:
        return 0
    if elapsed < 0.40:
        return 1
    if elapsed < 0.45:
        return 2
    return 3

# kind: drone, box, wall, civilian, enemy, puddle, hole, bar, fence
WIDTH = (24, 32, 100, 20, 24, 40, 48, 32, 48)
HEIGHT = (24, 28, 36, 32, 36, 4, 0, 28, 24)

# Several compact course patterns, rotated by section.
# This improves variety without loading large stage data.
PATTERNS = (
    ((120,3),(225,3),(355,1),(560,4),(670,4),(850,7),(1060,8),(1230,6),(1500,2),(1700,0)),
    ((95,4),(245,1),(425,3),(550,3),(780,0),(1000,7),(1210,4),(1320,4),(1500,6),(1690,3)),
    ((125,1),(300,4),(495,7),(680,3),(800,3),(980,2),(1180,0),(1390,8),(1580,4),(1730,6)),
    ((120,3),(300,0),(505,1),(690,4),(805,4),(990,8),(1140,7),(1320,3)),
    ((110,8),(270,3),(420,4),(640,2),(880,4),(1080,0),(1270,6),(1460,3),(1660,4)),
    ((110,4),(310,0),(510,2),(760,3),(930,4),(1130,7),(1380,4),(1580,8)),
    ((130,3),(340,4),(560,2),(810,4),(1020,6),(1240,4),(1470,7),(1660,3)),
    ((105,4),(300,8),(480,4),(690,2),(950,0),(1160,4),(1380,3),(1570,6)),
)
# Only the current day's course is instantiated. Later days use more
# thrown-ball enemies; the projectile pool remains two slots.
DAY_PATTERNS = ((0,1,2,3),(1,4,3,5),(4,2,5,6),(5,6,4,7),(6,7,5,4))
THROW_PERCENT = (50,60,70,80,95)
RETRY_X = 174
HUD_H = 25

TITLE_WAVE = ("wave0", "wave1", "wave2", "wave1")
# Local patrols stay within 20 px of their anchor. No per-person timers.
MOTION_MARGIN = 20
# Patrol and walk cycle by actual enemy sprite type (0-3).
ENEMY_WALK_SPEED = (8, 22, 38, 56)
ENEMY_WALK_FPS = (3, 6, 10, 15)

def motion_offset(i, kind, anim, aggression=1.0, enemy_type=0):
    if kind == 4:
        speed = ENEMY_WALK_SPEED[enemy_type] * aggression
    else:
        style = (i + i // 3) % 4
        if style == 0:
            return 0
        speed = 10 + style * 5
    phase = (int(anim * speed) + i * 23) % 100
    if phase < 10:
        return -20
    if phase < 50:
        return phase - 30
    if phase < 60:
        return 20
    return 80 - phase

def person_pose(i, kind, anim, aggression=1.0, enemy_type=0):
    offset = motion_offset(i, kind, anim, aggression, enemy_type)
    previous = motion_offset(i, kind, anim - .10, aggression, enemy_type)
    flip = offset < previous if offset != previous else True
    speed = ENEMY_WALK_FPS[enemy_type] * aggression if kind == 4 else 5 + i % 4
    frame = int(anim * speed) % 4 if offset != previous else 0
    return frame, flip

def drone_y(anim, i):
    # Independent 36 px flight paths; the last 5 px expose the underside.
    phase = (int(anim * 20) + i * 11) % 40
    return GROUND - 58 + min(phase, 40 - phase) * 36 // 20

def cube_y(anim):
    phase = int(anim * 10) % 12
    # Even at its lowest point the cube cannot be reached from ground level.
    return GROUND - 94 + min(phase, 12 - phase) // 2

def clock():
    return time.monotonic()

def sprite(name, x, y, flip=False):
    b, u, v, w, h = SPRITES[name]
    p.blt(int(x), int(y), b, u, v, -w if flip else w, h, CHAR_KEY if b < 2 else 0)

def big_text(x, y, text):
    # 10x14 bitmap glyphs; no per-glyph geometry or extra image bank.
    for ch in text:
        if ch != " ":
            i = FONT_CHARS.find(ch)
            if i >= 0:
                u, v = FONT_UV[i]
                p.blt(x, y, 0, u, v, 10, 14, CHAR_KEY)
        x += 12

def center_text(y, text):
    big_text((W - len(text) * 12 + 2) // 2, y, text)

class Game:
    def __init__(self):
        p.init(W, H, title="DENKO DASH!", fps=FPS)
        for i in range(3):
            p.images[i].load(0, 0, os.path.join(ASSET_DIR, "bank%d.png" % i))
        self.audio = Audio()
        self.stage = 0
        self.records = [None] * 5
        self.clear_times = [0.0] * 5
        self.best = None
        self.mode = 0
        self.last = clock()
        self.anim = 0.0
        self.title_tick = 0.0
        self.course = []
        self.first = 0
        self.audio.music()
        p.run(self.update, self.draw)

    def rand(self, n):
        # Small local PRNG: no extra runtime module or large state.
        self.rng = (1664525 * self.rng + 1013904223) & 0xffffffff
        return (self.rng >> 16) % n

    def object_width(self, i):
        k = self.course[i][1]
        return self.hole_widths[i] if k == 6 else WIDTH[k]

    def build_course(self):
        self.course = []
        sections = range(0, GOAL, 1800)
        for seg, base in enumerate(sections):
            pattern_id = DAY_PATTERNS[self.stage][seg]
            pattern = PATTERNS[pattern_id]
            shift = ((seg * 29 + self.stage * 13) % 41) - 20
            for idx, (offset, kind) in enumerate(pattern):
                # Selected later sections contain two nearby enemies, followed
                # by a longer empty stretch. Obstacles themselves stay put.
                if self.stage >= 2 and seg % 2 == 0 and kind == 4:
                    if pattern_id == 6 and offset == 340:
                        offset = 900
                    elif pattern_id == 7 and offset == 480:
                        offset = 190
                    elif pattern_id == 5 and offset == 1380:
                        offset = 1020
                    elif pattern_id == 4 and offset == 420:
                        offset = 970
                dx = shift if idx % 3 != 1 else -(shift // 2)
                x = base + offset + dx
                if x < GOAL - 150:
                    self.course.append([x, kind, 0])
        self.course.sort()
        # Vary enemy arrival gaps, keeping the authored obstacle sequence,
        # object count and sprite indices. Reserve clearance for both patrols.
        for i in range(len(self.course)):
            entry = self.course[i]
            if entry[1] != 4:
                continue
            anchor = entry[0]
            lo, hi = max(70, anchor - 90), min(GOAL - 150, anchor + 90)
            if i:
                prev = self.course[i - 1]
                pw = 72 if prev[1] == 6 else WIDTH[prev[1]]
                lo = max(lo, prev[0] + pw + (44 if prev[1] in (3, 4) else 28))
            if i + 1 < len(self.course):
                nxt = self.course[i + 1]
                hi = min(hi, nxt[0] - WIDTH[4] - (44 if nxt[1] in (3, 4) else 28))
            if hi >= lo:
                entry[0] = lo + self.rand(hi - lo + 1)
        # Give Tuesday and Thursday a short run-up before the first monster.
        # Keep the original random draws and all other object anchors.
        if self.stage in (1, 3):
            for entry in self.course:
                if entry[1] == 4:
                    entry[0] = (330 if self.stage == 1 else 410) + entry[0] % 17 - 8
                    break
            self.course.sort()
        self.first = 0
        # Reuse the wall state: 0 = cube present, 1 = collected, 2 = absent.
        # Rotate the sparse selection on retries without changing the course.
        self.cube_attempt = (getattr(self, "cube_attempt", -1) + 1) % 6
        wall_number = 0
        for entry in self.course:
            if entry[1] == 2:
                if (wall_number + self.stage + self.cube_attempt) % 3 != 0:
                    entry[2] = 2
                wall_number += 1
        self.hole_widths = bytearray(len(self.course))
        for i in range(len(self.course)):
            if self.course[i][1] == 6:
                r = self.rand(4)
                self.hole_widths[i] = HOLE_WIDTHS[0 if r < 2 else r - 1]
        # enemy_used: 0 = waiting, 1 = windup, 2 = ball released, 3 = finished.
        self.enemy_used = bytearray(len(self.course))
        self.enemy_clock = [0.0] * len(self.course)
        self.enemy_motion_start = [None] * len(self.course)
        self.enemy_delay = bytearray(len(self.course))
        self.enemy_range = bytearray(len(self.course))
        self.enemy_throw = bytearray(len(self.course))
        count = 0
        for i in range(len(self.course)):
            if self.course[i][1] == 4:
                if self.stage == 0:
                    self.enemy_throw[i] = int(i % 4 in (1, 3))
                else:
                    q = THROW_PERCENT[self.stage]
                    self.enemy_throw[i] = int((count + 1) * q // 100 > count * q // 100)
                # Independent, broad encounter ranges and windup durations.
                # Four shuffled-by-course order bands avoid identical sequences.
                if self.enemy_throw[i]:
                    self.enemy_range[i] = 78 + (count % 4) * 20 + self.rand(20)
                    self.enemy_delay[i] = 22 + self.rand(69)
                count += 1
        self.balls = [[0.0, 0.0], [0.0, 0.0]]  # x, remaining lifetime

    def enemy_motion(self, i):
        # Start on the right of the anchor when the player approaches.
        # No freezing during the approach, windup or recovery.
        start = self.enemy_motion_start[i]
        if start is None:
            return MOTION_MARGIN, 0, True
        elapsed = max(0.0, self.anim - start)
        speed = ENEMY_WALK_SPEED[self.enemy_type(i)] * AGGRESSION[self.stage]
        phase = (elapsed * speed) % (4 * MOTION_MARGIN)
        offset = MOTION_MARGIN - phase if phase < 2 * MOTION_MARGIN else phase - 3 * MOTION_MARGIN
        frame = int(elapsed * ENEMY_WALK_FPS[self.enemy_type(i)] * AGGRESSION[self.stage]) % 4
        return offset, frame, phase < 2 * MOTION_MARGIN

    def enemy_x(self, i):
        return self.course[i][0] + self.enemy_motion(i)[0]

    def enemy_type(self, i):
        return (i % 4) if self.enemy_throw[i] else (i % 4 if i % 4 in (0, 2) else i % 4 - 1)

    def powered(self):
        return self.elapsed < self.power_until

    def enemy_tick(self, d):
        powered = self.powered()
        body = 14 if self.slide > 0 else 30
        # Fixed-size projectile pool. No append or allocations during flight.
        for ball in self.balls:
            if ball[1] <= 0:
                continue
            ball[0] -= BALL_SPEED * AGGRESSION[self.stage] * d
            ball[1] -= d
            if ball[0] < self.x - 80:
                ball[1] = 0.0
                continue
            if abs(ball[0] - self.x) < 13 and self.y > GROUND - 28 and self.y - body < GROUND - 18:
                ball[1] = 0.0
                if not powered:
                    self.penalty(1.5, 3, -1)
                    return
        # Each nearby enemy advances its own timer, even when another is
        # winding up or has a ball in flight. A full ball pool defers release.
        for i in range(self.first, len(self.course)):
            anchor, kind, done = self.course[i]
            if anchor > self.x + 230:
                break
            if kind != 4 or done:
                continue
            if self.enemy_motion_start[i] is None:
                self.enemy_motion_start[i] = self.anim
            x = self.enemy_x(i)
            distance = x - self.x
            state = self.enemy_used[i]
            throwing = self.enemy_throw[i]
            if state == 0:
                limit = self.enemy_range[i] if throwing else 62 / AGGRESSION[self.stage]
                if 0 < distance <= limit:
                    self.enemy_used[i] = 1
                    self.enemy_clock[i] = 0.0
                continue
            if state == 3:
                continue
            self.enemy_clock[i] += d * AGGRESSION[self.stage]
            t = self.enemy_clock[i]
            if not throwing:
                if not powered and ENEMY_KICK_START <= t < ENEMY_KICK_END and self.x + 8 > x - 25 and self.x - 8 < x + 24 and self.y > GROUND - 22 and self.y - body < GROUND - 6:
                    self.enemy_used[i] = 3
                    self.penalty(1.5, 3, i)
                    return
                if t >= .85:
                    self.enemy_used[i] = 3
            elif state == 1 and t >= self.enemy_delay[i] / 100:
                if distance < -24:
                    self.enemy_used[i] = 3
                    continue
                for ball in self.balls:
                    if ball[1] <= 0:
                        ball[0] = x - 5
                        ball[1] = 1.8
                        self.enemy_used[i] = 2
                        self.enemy_clock[i] = 0.0
                        break
            elif state == 2 and t > .22:
                self.enemy_clock[i] = .23

    def reset(self):
        self.best = self.records[self.stage]
        self.limit = LIMITS[self.stage]
        self.x = 0.0
        self.y = float(GROUND)
        self.v = 0.0
        self.grounded = True
        self.kick = 0.0
        self.kick_air = False
        self.brake = False
        self.slide = 0.0
        self.stop = 0.0
        self.reason = 0
        self.hit = -1
        self.hit_frame = 0
        self.hit_x = 0
        self.hit_flip = True
        self.elapsed = 0.0
        self.power_until = 0.0
        self.fall_exit = None
        self.retry_armed = False
        self.retry_requested = False
        self.start = clock()
        self.last = self.start
        self.anim = 0.0
        self.mode = 1
        # Seed from the actual start time and a changing attempt counter.
        self.attempt = getattr(self, "attempt", 0) + 1
        self.rng = (int(self.start * 1000000) ^ (self.attempt * 2654435761)) & 0xffffffff
        self.build_course()
        self.audio.silence()
        self.audio.music()
        self.audio.effect(26)

    def penalty(self, seconds, reason, idx):
        self.stop = seconds
        self.reason = reason
        self.hit = idx
        if reason == 1:
            anchor = self.course[idx][0]
            self.hit_x = anchor + motion_offset(idx, 3, self.anim)
            self.hit_frame, self.hit_flip = person_pose(idx, 3, self.anim)
        self.kick = 0
        self.slide = 0
        self.audio.silence()
        self.audio.effect(29 if reason == 1 else 30)

    def start_pressed(self):
        for key in START_KEYS:
            if p.btnp(key):
                return True
        return False

    def start_held(self):
        for key in START_KEYS:
            if p.btn(key):
                return True
        return False

    def update(self):
        now = clock()
        dt = min(0.15, max(0.0, now - self.last))
        self.last = now
        self.title_tick += dt

        if self.mode == 0:
            self.audio.tick(False)
            if self.start_pressed():
                self.clear_times = [0.0] * 5
                self.reset()
            return

        if self.mode == 3:
            # Saturday is terminal, not a sixth playable stage.
            if not self.start_held():
                self.retry_armed = True
            top_pressed = (p.btnp(p.MOUSE_BUTTON_LEFT) and 48 <= p.mouse_x < 192 and 214 <= p.mouse_y < 239)
            key_pressed = self.start_pressed() and not p.btnp(p.MOUSE_BUTTON_LEFT)
            if self.retry_armed and now >= self.retry_after and (top_pressed or key_pressed):
                p.images[2].load(0, 0, os.path.join(ASSET_DIR, "bank2.png"))
                self.stage = 0
                self.mode = 0
                self.audio.silence()
                self.audio.music()
            return

        if self.mode == 2:
            if self.stage == 4 and self.elapsed <= self.limit and now >= self.retry_after + 2.0:
                self.end_week()
                return
            # Accept a new edge OR a held button after release. Do not
            # automatically retry from a key held when crossing the goal.
            held = self.start_held()
            if not held:
                self.retry_armed = True
            if self.start_pressed() or (self.retry_armed and held):
                self.retry_requested = True
            if self.retry_requested and now >= self.retry_after:
                if self.elapsed <= self.limit:
                    if self.stage == 4:
                        self.end_week()
                        return
                    self.stage += 1
                self.reset()
            return

        # HUD retry is consumed before any movement or attack input.
        if p.btnp(p.MOUSE_BUTTON_LEFT) and RETRY_X <= p.mouse_x < W and 0 <= p.mouse_y < HUD_H:
            self.reset()
            return
        self.elapsed = now - self.start
        self.anim += dt
        if self.stop > 0:
            self.stop = max(0.0, self.stop - dt)
            return
        if self.fall_exit is not None:
            self.audio.tick(self.elapsed >= self.limit - 10)
            self.step(dt)
            return

        self.audio.tick(self.elapsed >= self.limit - 10)
        jump = (
            p.btnp(p.KEY_Z)
            or p.btnp(p.KEY_UP)
            or p.btnp(p.KEY_SPACE)
            or (p.btnp(p.MOUSE_BUTTON_LEFT) and TOUCH_COL <= p.mouse_x < TOUCH_COL * 2)
        )
        kick = p.btnp(p.KEY_X) or p.btnp(p.KEY_RIGHT) or (p.btnp(p.MOUSE_BUTTON_LEFT) and TOUCH_COL * 2 <= p.mouse_x < TOUCH_COL * 3)
        slide = (
            p.btnp(p.KEY_C)
            or p.btnp(p.KEY_DOWN)
            or (p.btnp(p.MOUSE_BUTTON_LEFT) and p.mouse_x >= TOUCH_COL * 3)
        )
        self.brake = p.btn(p.KEY_LEFT) or (p.btn(p.MOUSE_BUTTON_LEFT) and p.mouse_x < TOUCH_COL)
        if jump and self.grounded:
            self.v = -240.0
            self.grounded = False
            self.slide = 0
            self.audio.effect(27)
        self.kick = max(0.0, self.kick - dt)
        if kick and self.kick <= 0.0 and self.slide <= 0.0:
            self.kick = KICK_TIME
            self.kick_air = not self.grounded
            self.audio.effect(28)
        if slide and self.grounded and self.kick <= 0.0 and self.slide <= 0.0:
            self.slide = SLIDE_TIME

        n = max(1, int(dt * 120) + 1)
        for _ in range(n):
            self.step(dt / n)
            if self.stop > 0 or self.mode != 1:
                break

    def step(self, d):
        oldy = self.y
        if self.fall_exit is not None:
            self.v += 660 * d
            self.y += self.v * d
            if self.y > GROUND + 65:
                self.x = max(self.x, self.fall_exit)
                self.fall_exit = None
                self.y = float(GROUND)
                self.v = 0.0
                self.grounded = True
                self.penalty(3.0, 2, -1)
            return
        powered = self.powered()
        speed = BRAKE_SPEED if self.brake else 120.0
        if powered:
            speed *= POWER_MULT
        for i in range(self.first, len(self.course)):
            x, k, done = self.course[i]
            if x > self.x + 40:
                break
            if not powered and k == 5 and x - 8 < self.x < x + WIDTH[k] and self.y >= GROUND - 1:
                speed = min(speed, 55.0)
        if self.slide > 0:
            # Exact integration even across the deceleration boundary.
            active = min(d, self.slide)
            remaining = max(0.0, self.slide - active)
            self.x += speed * (slide_integral(self.slide) - slide_integral(remaining) + d - active)
            self.slide = remaining
        else:
            self.x += speed * d
        self.v += 660 * d
        self.y += self.v * d
        self.grounded = False
        floor = GROUND
        hole = False
        hole_exit = 0
        while self.first < len(self.course) and self.course[self.first][0] + self.object_width(self.first) < self.x - 150 - MOTION_MARGIN:
            self.first += 1

        for i in range(self.first, len(self.course)):
            x, k, done = self.course[i]
            w = self.object_width(i)
            h = HEIGHT[k]
            if x > self.x + 44 + MOTION_MARGIN:
                break
            if done and k != 2:
                continue
            if k == 3:
                x += motion_offset(i, k, self.anim)
            elif k == 4:
                x = self.enemy_x(i)
            overlap = self.x + 8 > x and self.x - 8 < x + w
            if k == 6 and x + 4 < self.x < x + w - 4:
                hole = True
                hole_exit = x + w + 12
            if k in (1, 2, 8) and overlap and oldy <= GROUND - h + 1 and self.y >= GROUND - h and self.v >= 0:
                floor = min(floor, GROUND - h)

            # Wall state only controls the cube; landing surface is always present.
            if k == 2 and not done:
                cx = x + w // 2
                cy = cube_y(self.anim)
                if abs(self.x - cx) < 16 and self.y > cy and self.y - 30 < cy + 14:
                    self.course[i][2] = 1
                    self.power_until = self.elapsed + POWER_TIME
                    powered = True
                    self.audio.effect(26)

            attack = self.kick > 0 or self.slide > 0
            reach = 28 if self.kick > 0 else 18
            body = 14 if self.slide > 0 else 30

            if powered:
                if k == 3:
                    # Invincible Denko does not hurt pedestrians.
                    continue
                if k in (1, 4) and self.x + 18 > x and self.x - 8 < x + w and self.y > GROUND - h and self.y - body < GROUND:
                    self.course[i][2] = 1
                    continue
                if k == 0 and self.x + 18 > x and self.x - 8 < x + w and self.y > drone_y(self.anim, i) and self.y - body < drone_y(self.anim, i) + 18:
                    self.course[i][2] = 1
                    continue
                if k == 0:
                    continue

            if k in (1, 3, 4) and attack and self.x + reach > x and self.x - 8 < x + w and self.y > GROUND - h and self.y - body < GROUND:
                self.course[i][2] = 1
                if k == 3:
                    self.penalty(2.0, 1, i)
                    return
                continue

            if k == 0:
                top = drone_y(self.anim, i)
                bottom = top + 18
                if self.y > top and self.y - body < bottom:
                    # A slide can strike the robot only at its lowest altitude.
                    # At intermediate altitude it hits Denko; at high altitude
                    # the vertical hitboxes do not overlap.
                    low_slide = self.slide > 0 and top >= GROUND - 26
                    if (low_slide or (self.kick > 0 and self.kick_air)) and self.x + reach > x and self.x - 8 < x + w:
                        self.course[i][2] = 1
                        continue
                    if overlap:
                        self.course[i][2] = 1
                        self.penalty(1.5, 3, i)
                        return
                continue

            if not overlap:
                continue
            if k == 4 and self.enemy_throw[i] and self.enemy_used[i] == 2 and self.y > GROUND - h and self.y - body < GROUND:
                # Throwers still have a dangerous body after the ball leaves.
                # A player attack (or power-up) wins in the earlier checks.
                self.course[i][2] = 1
                self.penalty(1.5, 3, i)
                return
            if k == 1 and self.y > GROUND - h + 3 and oldy > GROUND - h + 1:
                self.x = min(self.x, x - 8)
                self.v = -205.0
                self.grounded = False
                self.y = min(self.y, GROUND - 1)
            if k == 7 and self.y > GROUND - 45 and self.y - body < GROUND - 25:
                self.course[i][2] = 1
                self.penalty(1.0, 3, i)
                return

        if (not hole or floor < GROUND) and self.v >= 0 and self.y >= floor and oldy <= floor + 2:
            self.y = float(floor)
            self.v = 0.0
            self.grounded = True
        if hole and floor == GROUND and self.y >= GROUND and self.v >= 0:
            # A boost cannot bridge a hole by speed alone. Falling starts
            # at the missing floor and uses the same recovery penalty.
            self.fall_exit = hole_exit
            self.power_until = 0.0
            self.grounded = False
            self.kick = 0.0
            self.slide = 0.0
            return
        if self.y > GROUND + 65:
            self.x += 55
            self.y = float(GROUND)
            self.v = 0.0
            self.grounded = True
            self.power_until = 0.0
            self.penalty(3.0, 2, -1)
            return
        self.enemy_tick(d)
        if self.stop > 0:
            return
        if self.x >= GOAL:
            self.mode = 2
            self.retry_after = clock() + .45
            self.retry_armed = not self.start_held()
            self.retry_requested = False
            self.audio.silence()
            self.audio.effect(31 if self.elapsed <= self.limit else 32)
            if self.elapsed <= self.limit:
                self.clear_times[self.stage] = self.elapsed
            if self.best is None or self.elapsed < self.best:
                self.best = self.elapsed
                self.records[self.stage] = self.best

    def end_week(self):
        self.audio.silence()
        # Overwrite existing bank 2 only after all five days are cleared.
        p.images[2].load(0, 0, os.path.join(ASSET_DIR, "saturday.png"))
        self.course = []
        self.enemy_used = bytearray()
        self.enemy_clock = []
        self.enemy_motion_start = []
        self.enemy_delay = bytearray()
        self.enemy_range = bytearray()
        self.enemy_throw = bytearray()
        self.hole_widths = bytearray()
        self.total_time = sum(self.clear_times)
        self.mode = 3
        self.retry_after = clock() + 1.0
        self.retry_armed = False
        self.audio.saturday()

    def background(self, cam):
        p.cls(12)
        off = int(cam * 0.08) % 256
        for x in range(-off, W, 256):
            p.blt(x, 46, 2, 0, 232, 256, 16)
        off = int(cam * 0.15) % 256
        for x in range(-off, W, 256):
            p.blt(x, GROUND - 32, 2, 0, 72, 256, 32)
        for j in range(W // 64 + 2):
            idx = int(cam * 0.4) // 64 + j + self.stage * 2
            sprite("b%d" % (1 + idx % 6), j * 64 - int(cam * 0.4) % 64, GROUND - 64)
        p.rect(0, GROUND, W, H - GROUND, 1)
        p.rect(0, GROUND, W, 5, 13)
        for j in range(W // 16 + 2):
            p.rect(j * 16 - int(cam) % 16, GROUND + 14, 8, 2, 6)

    def title_label(self, cx, y, text):
        # Intermediate 8x11 font, title only. No extra bitmap or image bank.
        glyphs = (('D',(30,17,17,17,17,17,30)),
                  ('E',(31,16,16,30,16,16,31)),
                  ('I',(31,4,4,4,4,4,31)),
                  ('K',(17,18,20,24,20,18,17)),
                  ('L',(16,16,16,16,16,16,31)),
                  ('M',(17,27,21,21,17,17,17)),
                  ('N',(17,25,21,19,17,17,17)),
                  ('O',(14,17,17,17,17,17,14)),
                  ('P',(30,17,17,30,16,16,16)),
                  ('S',(15,16,16,14,1,1,30)))
        xb = (0, 2, 3, 5, 6, 8)
        yb = (0, 2, 3, 5, 6, 8, 9, 11)
        x = cx - (len(text) * 9 - 1) // 2
        for ch in text:
            for letter, rows in glyphs:
                if letter != ch:
                    continue
                for r in range(7):
                    c = 0
                    while c < 5:
                        if not (rows[r] & (16 >> c)):
                            c += 1
                            continue
                        first = c
                        while c < 5 and rows[r] & (16 >> c):
                            c += 1
                        p.rect(x + xb[first], y + yb[r], xb[c] - xb[first], yb[r+1] - yb[r], 7)
                break
            x += 9

    def draw_title(self):
        p.cls(1)
        p.rectb(3, 3, W - 6, H - 6, 7)
        sprite("title", (W - 126) // 2, 14)
        sprite("message", (W - 156) // 2, 35)
        p.line(9, 60, W - 10, 60, 13)
        sprite("portrait", 77, 71 + int(self.title_tick * 2) % 2)
        for i in range(6):
            sprite("n%d_0" % i, 11 + (i % 2) * 27, 70 + (i // 2) * 34)
        for i in range(4):
            sprite("e%d_0" % i, 178 + (i % 2) * 27, 70 + (i // 2) * 37, True)
        sprite("drone", 191, 145)
        self.title_label(38, 182, "PEOPLE")
        self.title_label(120, 182, "DENKO")
        self.title_label(202, 182, "ENEMIES")
        p.rect(24, 208, 192, 22, 5 if int(self.title_tick * 3) % 2 else 8)
        p.rectb(24, 208, 192, 22, 7)
        center_text(212, "PRESS TO START")

    def draw(self):
        if self.mode == 3:
            p.blt(0, 0, 2, 0, 0, W, H)
            p.rect(0, 192, W, 48, 1)
            center_text(195, "TOTAL %.1f/%dS" % (self.total_time, TOTAL_LIMIT))
            p.rect(48, 214, 144, 24, 5)
            p.rectb(48, 214, 144, 24, 7)
            center_text(219, "TOP")
            return
        if self.mode == 0:
            self.draw_title()
            return

        cam = max(0, int(self.x) - 48)
        self.background(cam)
        if GOAL - cam < W + 100:
            sprite("b0", GOAL - cam - 20, GROUND - 64)

        for i in range(self.first, len(self.course)):
            x, k, done = self.course[i]
            if x - cam > W + MOTION_MARGIN:
                break
            if done and k != 2 and not (self.stop > 0 and self.hit == i and k == 3):
                continue
            if k == 3:
                x = self.hit_x if done else x + motion_offset(i, k, self.anim)
            elif k == 4:
                x = self.enemy_x(i)
            sx = int(x - cam)
            if sx >= W or sx + self.object_width(i) < 0:
                continue
            if k == 0:
                yy = drone_y(self.anim, i)
                sprite("drone", sx, yy)
                p.rect(sx + 16, yy + 7, 3, 3, 8 if int(self.anim * 8) % 2 else 10)
            elif k == 1:
                sprite("o2", sx, GROUND - 28)
            elif k == 2:
                p.rect(sx, GROUND - 36, 100, 36, 13)
                p.rect(sx, GROUND - 36, 100, 3, 7)
                for r in range(3):
                    p.line(sx, GROUND - 25 + r * 12, sx + 99, GROUND - 25 + r * 12, 5)
                    for j in range(5):
                        p.line(sx + j * 20 + (r % 2) * 8, GROUND - 35 + r * 12, sx + j * 20 + (r % 2) * 8, GROUND - 25 + r * 12, 5)
                if not done:
                    cx = sx + WIDTH[k] // 2
                    cy = cube_y(self.anim)
                    p.rect(cx - 8, cy, 16, 14, 1)
                    p.rect(cx - 7, cy + 1, 14, 12, 11)
                    p.rect(cx - 5, cy + 2, 10, 9, 10)
                    p.line(cx - 5, cy + 2, cx + 4, cy + 2, 7)
                    p.line(cx - 5, cy + 3, cx - 5, cy + 10, 7)
                    p.line(cx + 4, cy + 3, cx + 4, cy + 10, 9)
                    p.line(cx - 4, cy + 10, cx + 4, cy + 10, 9)
                    p.line(cx - 2, cy + 4, cx + 2, cy + 4, 7)
                    p.line(cx, cy + 4, cx, cy + 9, 7)
            elif k == 3:
                if done:
                    recoil = 3 if self.stop > 1.7 else 0
                    sprite("n%d_%d" % (i % 6, self.hit_frame), sx + recoil, GROUND - 32 - recoil, self.hit_flip)
                    if self.stop > 1.7:
                        big_text(sx + 2, GROUND - 56, "!!")
                        p.line(sx - 2, GROUND - 38, sx - 5, GROUND - 41, 7)
                        p.line(sx + 20, GROUND - 38, sx + 23, GROUND - 41, 7)
                    else:
                        p.line(sx + 7, GROUND - 37, sx + 10, GROUND - 34, 8)
                        p.line(sx + 13, GROUND - 37, sx + 10, GROUND - 34, 8)
                else:
                    frame, flip = person_pose(i, k, self.anim, AGGRESSION[self.stage])
                    sprite("n%d_%d" % (i % 6, frame), sx, GROUND - 32, flip)
            elif k == 4:
                _, frame, flip = self.enemy_motion(i)
                state = self.enemy_used[i]
                t = self.enemy_clock[i]
                is_kick = not self.enemy_throw[i]
                windup = ENEMY_KICK_START if is_kick else self.enemy_delay[i] / 100
                if state == 1 and t < windup:
                    # Brief visible preparation before the throw, while still moving.
                    sprite("e%d_%d" % (self.enemy_type(i), 0 if t >= windup - .14 else frame), sx, GROUND - 36, True if t >= windup - .14 else flip)
                    if self.stage == 0:
                        big_text(max(0, min(W - 72, sx - 14)), GROUND - 54, "KICK!" if is_kick else "THROW!")
                elif is_kick and state == 1 and t < ENEMY_KICK_END:
                    sprite("ek%d" % self.enemy_type(i), sx - 20, GROUND - 36, True)
                elif not is_kick and state == 2 and t < .22:
                    sprite("ea%d" % self.enemy_type(i), sx - 8, GROUND - 36, True)
                else:
                    sprite("e%d_%d" % (self.enemy_type(i), frame), sx, GROUND - 36, flip)
            elif k == 5:
                sprite("o11", sx, GROUND - 8)
            elif k == 6:
                p.rect(sx, GROUND, self.object_width(i), H - GROUND, 0)
            elif k == 7:
                p.rect(sx + 28, GROUND - 45, 4, 45, 5)
                p.rect(sx, GROUND - 45, 32, 20, 10)
                for j in range(4):
                    p.rect(sx + j * 8, GROUND - 45, 4, 20, 0)
                p.rectb(sx, GROUND - 45, 32, 20, 7)
                if self.stage == 0:
                    big_text(sx - 12, GROUND - 62, "SLIDE")
            elif k == 8:
                sprite("o7", sx, GROUND - 24)

        for ball in self.balls:
            if ball[1] > 0:
                bx = int(ball[0] - cam)
                if -5 <= bx <= W + 5:
                    p.rect(bx - 4, GROUND - 27, 9, 9, 8)
                    p.rect(bx - 3, GROUND - 26, 7, 7, 10)
                    p.rect(bx - 1, GROUND - 25, 4, 3, 7)
                    p.line(bx - 2, GROUND - 18, bx + 2, GROUND - 18, 8)
        hx = int(self.x - cam) - 14
        hy = int(self.y) - 40
        if self.mode == 2:
            name = "idle0" if self.elapsed <= self.limit else "bow2"
        elif self.stop > 0:
            name = (
                ("bow0" if self.stop > 1.7 else "bow1" if self.stop > 0.4 else "bow2")
                if self.reason == 1
                else "slide2" if self.reason == 2 else "hurt1"
            )
        elif self.kick > 0:
            name = ("air" if self.kick_air else "kick") + str(kick_frame(self.kick))
        elif self.slide > 0:
            name = "slide%d" % (0 if self.slide > 0.45 else 1)
        elif not self.grounded:
            name = "jump%d" % (0 if self.v < -120 else 1 if self.v < 0 else 2 if self.v < 120 else 3)
        else:
            name = "run%d" % (int(self.anim * (10 if self.brake and self.powered() else 7 if self.brake else 21 if self.powered() else 14)) % 8)
        sprite(name, hx, hy)
        if self.mode == 1 and self.powered():
            # Small speed streaks; the character remains fully visible.
            p.line(hx - 9, hy + 14, hx - 1, hy + 14, 10)
            p.line(hx - 15, hy + 25, hx - 2, hy + 25, 7)
            p.line(hx - 7, hy + 34, hx, hy + 34, 11)

        p.rect(0, 0, W, 25, 8 if self.elapsed > self.limit - 10 else 4 if self.elapsed > self.limit - 20 else 1)
        big_text(5, 5, "%05.1f/%d" % (self.elapsed, self.limit))
        big_text(118, 5, "%3d%%" % min(100, int(self.x * 100 / GOAL)))
        if self.mode == 1:
            p.rect(RETRY_X, 1, W - RETRY_X - 1, HUD_H - 2, 5)
            p.rectb(RETRY_X, 1, W - RETRY_X - 1, HUD_H - 2, 7)
            big_text(RETRY_X + 4, 5, "RETRY")
        center_text(29, DAYS[self.stage])
        if self.elapsed > self.limit and self.mode == 1:
            p.rect(154, 47, 86, 20, 8)
            big_text(165, 50, "LATE!")
        if self.brake and self.mode == 1 and self.stop <= 0:
            p.rect(0, 47, 72, 20, 1)
            big_text(6, 50, "BRAKE")
        if self.mode == 1 and self.powered():
            remaining = max(0.0, self.power_until - self.elapsed)
            p.rect(8, 68, W - 16, 25, 1)
            center_text(70, "POWER %.1f" % remaining)
            p.rect(12, 86, W - 24, 4, 5)
            p.rect(12, 86, max(1, int((W - 24) * remaining / POWER_TIME)), 4, 10)
        if self.stop > 0:
            p.rect(8, 90, W - 16, 26, 1)
            center_text(96, "SORRY! +2 SEC" if self.reason == 1 else "WATCH YOUR STEP!" if self.reason == 2 else "OUCH!")
        if self.mode == 2:
            p.rect(8, 32, W - 16, 172, 1)
            p.rectb(8, 32, W - 16, 172, 7)
            center_text(36, DAYS[self.stage])
            center_text(52, ("GAME CLEAR!" if self.stage == 4 else "ON TIME!") if self.elapsed <= self.limit else "LATE!")
            center_text(71, "TIME %.2f" % self.elapsed)
            center_text(89, "BEST %.2f" % self.best)
            sprite("n0_0", 142, 112, True)
            sprite("idle0" if self.elapsed <= self.limit else "bow2", 88, 108)
            center_text(154, "WELL DONE!" if self.elapsed <= self.limit else "HURRY NEXT TIME!")
            p.rect(24, 173, W - 48, 26, 5)
            p.rectb(24, 173, W - 48, 26, 7)
            center_text(179, ("NEXT DAY" if self.stage < 4 else "SATURDAY!") if self.elapsed <= self.limit else "PRESS TO RETRY")
        else:
            for i, label in enumerate(("SLOW", "JUMP", "KICK", "SLIDE")):
                p.rect(i * TOUCH_COL, H - 22, TOUCH_COL, 22, 1)
                p.rectb(i * TOUCH_COL, H - 22, TOUCH_COL, 22, 7)
                big_text(i * TOUCH_COL + (TOUCH_COL - len(label) * 12 + 2) // 2, H - 18, label)

if __name__ == "__main__":
    Game()
