"""Hostel Heights — a self-contained, original Pygame pixel adventure."""
import math
import random
import sys
from dataclasses import dataclass

import pygame

random.seed(11)
pygame.init()

# A small internal canvas gives the game its crisp pixel-art look.
VW, VH, SCALE = 480, 270, 3
screen = pygame.display.set_mode((VW * SCALE, VH * SCALE))
pygame.display.set_caption("Hostel Heights")
canvas = pygame.Surface((VW, VH))
clock = pygame.time.Clock()
FONT = pygame.font.Font(None, 11)
FONT_BIG = pygame.font.Font(None, 22)
FONT_HUGE = pygame.font.Font(None, 34)

SKY = (17, 29, 61)
INK = (9, 13, 30)
WHITE = (238, 246, 255)
MINT = (101, 239, 198)
GOLD = (255, 205, 97)


def rect(x, y, w, h):
    return pygame.Rect(int(x), int(y), int(w), int(h))


def label(surface, message, x, y, color=WHITE, font=FONT, center=False):
    image = font.render(message, False, color)
    if center:
        x -= image.get_width() // 2
    surface.blit(image, (int(x), int(y)))


def panel(surface, box, fill=(12, 20, 45, 225), edge=(87, 133, 203)):
    lay = pygame.Surface(box.size, pygame.SRCALPHA)
    lay.fill(fill)
    surface.blit(lay, box.topleft)
    pygame.draw.rect(surface, edge, box, 1)


@dataclass
class Actor:
    x: float
    y: float
    name: str
    shirt: tuple
    hair: tuple
    direction: int = 1


class Player(Actor):
    def __init__(self):
        super().__init__(80, 216, "Dev", (55, 127, 222), (34, 28, 38))
        self.vx = self.vy = 0.0
        self.grounded = False
        self.climbing = False
        self.walk = 0.0
        self.hearts = 3
        self.coyote = 0
        self.jump_request = 0
        self.attack_flash = 0

    @property
    def hitbox(self):
        return rect(self.x - 5, self.y - 20, 10, 20)


class World:
    def __init__(self):
        # Platforms read bottom-to-top like a real, stacked building.
        self.solids = [
            rect(0, 245, 480, 30),        # courtyard foundation
            rect(28, 201, 218, 9), rect(271, 201, 181, 9),  # ground floor ceilings
            rect(28, 142, 424, 9),         # first floor
            rect(28, 83, 424, 9),          # second floor
            rect(28, 24, 424, 9),          # rooftop / third level
            rect(20, 23, 8, 222), rect(452, 23, 8, 222),    # walls
        ]
        self.ladders = [rect(230, 151, 17, 50), rect(230, 92, 17, 50), rect(230, 33, 17, 50)]
        self.npcs = [
            Actor(286, 138, "Aarav", (245, 151, 84), (31, 24, 31)),
            Actor(322, 138, "Isha", (244, 205, 83), (36, 34, 47)),
            Actor(358, 138, "Kabir", (92, 199, 174), (24, 27, 41)),
            Actor(394, 138, "Zoya", (181, 121, 227), (45, 27, 50)),
            Actor(343, 197, "Meera", (185, 88, 108), (62, 35, 31)),
        ]
        self.items = {
            "breakfast_tray": [340, 188, False], "training_band": [404, 70, False],
            "dinner_token": [412, 188, False],
        }
        self.quest = 0
        self.score = 0
        self.streak = 0
        self.mission_ticks = 60 * 95
        self.setbacks = 0
        self.checkpoint = (80, 201)
        self.particles = []
        self.rain = [[random.randrange(VW), random.randrange(VH), random.randrange(1, 3)] for _ in range(68)]
        self.message = ["AARAV", "Hey Dev! Welcome to Hostel Heights. Meet me by the mess."]
        self.message_timer = 330
        self.notice = ""
        self.time = 0
        self.duel_active = False
        self.duel_hits = 0
        self.duel_cooldown = 0

    def add_message(self, speaker, words):
        self.message = [speaker, words]
        self.message_timer = 270

    def award(self, amount, speaker, words):
        self.score += amount + self.streak * 5
        self.streak = min(8, self.streak + 1)
        self.mission_ticks = min(60 * 99, self.mission_ticks + 60 * 13)
        # A completed task becomes a safe restart point rather than a harsh full reset.
        self.checkpoint = (self.checkpoint_for_quest()[0], self.checkpoint_for_quest()[1])
        self.add_message(speaker, words + f"  +{amount + (self.streak - 1) * 5} score!")

    def checkpoint_for_quest(self):
        if self.quest >= 7: return (280, 142)
        if self.quest >= 4: return (385, 83)
        if self.quest >= 2: return (300, 142)
        return (150, 201)

    def setback(self, words):
        self.score = max(0, self.score - 20)
        self.streak = 0
        self.setbacks += 1
        self.mission_ticks = 60 * 55
        self.add_message("MISSION RESET", words + "  -20 score. Keep going!")

    def update(self, hero):
        if self.quest < 9:
            self.mission_ticks -= 1
            if self.mission_ticks <= 0:
                self.setback("You lost track of time.")
        if hero.y > 258:
            hero.x, hero.y, hero.vx, hero.vy = *self.checkpoint, 0, 0
            self.setback("You took a wrong route back to the courtyard.")
        self.duel_cooldown = max(0, self.duel_cooldown - 1)
        hero.attack_flash = max(0, hero.attack_flash - 1)
        # Everyone normally lives in Hall 1; missions briefly draw friends into other rooms.
        zoya = next(n for n in self.npcs if n.name == "Zoya")
        kabir = next(n for n in self.npcs if n.name == "Kabir")
        if self.quest == 3:
            zoya.x, zoya.y = 100, 79
        else:
            zoya.x, zoya.y = 394, 138
        if self.quest == 4:
            kabir.x, kabir.y = 402, 79
        else:
            kabir.x, kabir.y = 358, 138

    def physics(self, hero, pressed):
        left = pressed[pygame.K_a] or pressed[pygame.K_LEFT]
        right = pressed[pygame.K_d] or pressed[pygame.K_RIGHT]
        touching_ladder = any(hero.hitbox.colliderect(l) for l in self.ladders)
        hero.climbing = touching_ladder and (pressed[pygame.K_w] or pressed[pygame.K_UP] or pressed[pygame.K_s] or pressed[pygame.K_DOWN])
        wanted = (-1 if left else 0) + (1 if right else 0)
        # Acceleration / friction make movement responsive without looking mechanical.
        hero.vx += wanted * .18
        hero.vx *= .74 if wanted == 0 else .92
        hero.vx = max(-1.55, min(1.55, hero.vx))
        if wanted:
            hero.direction = wanted
            hero.walk += abs(hero.vx) * .8
        if hero.climbing:
            vertical = (-1 if pressed[pygame.K_w] or pressed[pygame.K_UP] else 0) + (1 if pressed[pygame.K_s] or pressed[pygame.K_DOWN] else 0)
            hero.vy = vertical * 1.15
        else:
            hero.vy = min(hero.vy + .22, 4.0)
            hero.coyote = 7 if hero.grounded else max(0, hero.coyote - 1)
            hero.jump_request = max(0, hero.jump_request - 1)
            if hero.jump_request and hero.coyote:
                hero.vy = -4.6
                hero.grounded = False
                hero.jump_request = 0
                hero.coyote = 0
                for _ in range(8):
                    self.particles.append([hero.x, hero.y, random.uniform(-.8, .8), random.uniform(.2, 1.1), 18, (174, 211, 255)])
        hero.x += hero.vx
        hero.x = max(34, min(445, hero.x))
        # horizontal collision
        hb = hero.hitbox
        for wall in self.solids:
            if hb.colliderect(wall):
                if hero.vx > 0: hero.x = wall.left - 5
                elif hero.vx < 0: hero.x = wall.right + 5
                hero.vx = 0
                hb = hero.hitbox
        hero.y += hero.vy
        hero.grounded = False
        hb = hero.hitbox
        for ground in self.solids:
            # The central ladder well is open, so the player can climb between floors.
            in_ladder_well = 224 <= hero.x <= 253 and ground.width > 100
            if hero.climbing and in_ladder_well:
                continue
            if hb.colliderect(ground):
                if hero.vy >= 0:
                    hero.y = ground.top
                    if not hero.grounded and hero.vy > 1.5:
                        for _ in range(5):
                            self.particles.append([hero.x, hero.y, random.uniform(-.6, .6), random.uniform(-.2, .2), 12, (180, 203, 244)])
                    hero.grounded = True
                elif hero.vy < 0:
                    hero.y = ground.bottom + 20
                hero.vy = 0
                hb = hero.hitbox

    def nearby(self, hero):
        candidates = []
        for n in self.npcs:
            candidates.append((math.hypot(hero.x - n.x, hero.y - n.y), "npc", n))
        for key, v in self.items.items():
            if not v[2]: candidates.append((math.hypot(hero.x - v[0], hero.y - v[1]), "item", key))
        candidates.sort(key=lambda a: a[0])
        return candidates[0] if candidates and candidates[0][0] < 28 else None

    def interact(self, hero):
        near = self.nearby(hero)
        if not near: return
        _, kind, target = near
        if kind == "item":
            required = {"breakfast_tray": 1, "training_band": 4, "dinner_token": 7}[target]
            if self.quest < required:
                self.add_message("NOT YET", "Complete the current mission first—your friends will point the way.")
                return
            self.items[target][2] = True
            if target == "breakfast_tray":
                self.quest = max(self.quest, 2)
                self.award(45, "BREAKFAST TRAY", "DEV: Got it. Isha is waiting in Hall 1!")
            elif target == "training_band":
                self.quest = max(self.quest, 5)
                self.award(65, "TRAINING BAND", "KABIR: Nice! Take it to Aarav in the hall for a friendly spar.")
            else:
                self.quest = max(self.quest, 8)
                self.award(75, "DINNER TOKEN", "DEV: Dinner time. Bring the token back to your hall crew.")
            return
        if target.name == "Aarav":
            if self.quest == 0:
                self.quest = 1
                self.award(30, "AARAV ↔ DEV", "AARAV: Welcome to Hall 1! Start at the breakfast counter downstairs.")
            elif self.quest == 2:
                self.quest = 3
                self.award(50, "ISHA ↔ DEV", "ISHA: Thanks! Zoya is studying in the library upstairs—go find her.")
            elif self.quest == 5:
                self.add_message("AARAV", "Ready for a friendly three-hit spar? Press F near me—no grudges, just practice!")
            elif self.quest == 6:
                self.quest = 7
                self.award(110, "AARAV ↔ DEV", "AARAV: Great spar! We are friends first. Now grab dinner tokens from the mess.")
            elif self.quest == 8:
                self.quest = 9
                self.award(180, "HALL 1 CREW", "Everyone shares dinner, laughs, and ends the day together. Mission complete!")
            else:
                self.add_message("AARAV", "Hall 1 is home. Every mission starts with your crew.")
        elif target.name == "Meera":
            if self.quest == 1: self.add_message("MEERA", "Breakfast is ready. Your glowing tray is beside the canteen counter.")
            elif self.quest == 7: self.add_message("MEERA", "Dinner token is at the right counter. Your hall is waiting!")
            else: self.add_message("MEERA", "Breakfast, lunch, and dinner—this mess keeps every mission moving!")
        elif target.name == "Zoya":
            if self.quest == 3:
                self.quest = 4
                self.award(75, "ZOYA ↔ DEV", "ZOYA: Kabir left a training band in Music Room B. Bring it to the hall.")
            else: self.add_message("ZOYA", "The library is quiet, but the Hall 1 crew is never far away.")
        elif target.name == "Isha":
            if self.quest == 2:
                self.quest = 3
                self.award(60, "ISHA ↔ DEV", "ISHA: Breakfast powers the crew! Find Zoya in the floor-two library.")
            else: self.add_message("ISHA", "Our shared hall is the best place to plan a mission.")
        elif target.name == "Kabir":
            self.add_message("KABIR", "Music Room B is upstairs. You will spot the glowing training band.")

    def spar(self, hero):
        aarav = next(n for n in self.npcs if n.name == "Aarav")
        close = math.hypot(hero.x - aarav.x, hero.y - aarav.y) < 42
        if self.quest != 5 or not close:
            self.add_message("PRACTICE", "Find Aarav in Hall 1 when the friendly spar mission is active.")
            return
        if not self.duel_active:
            self.duel_active = True
            self.duel_hits = 0
            self.add_message("AARAV", "Round starts! Tap F three times near me. Keep it friendly and focused.")
            return
        if self.duel_cooldown:
            return
        self.duel_cooldown = 16
        self.duel_hits += 1
        hero.attack_flash = 8
        self.particles.extend([[aarav.x, aarav.y - 15, random.uniform(-1.1, 1.1), random.uniform(-1.4, -.3), 18, GOLD] for _ in range(10)])
        if self.duel_hits >= 3:
            self.duel_active = False
            self.quest = 6
            self.award(120, "SPAR COMPLETE", "AARAV: Good match, Dev! We shake hands and call it a draw.")
        else:
            self.add_message("SPAR SCORE", f"Clean practice hit {self.duel_hits}/3. Aarav nods and resets his stance.")

    def objective(self):
        return [
            "Level 1 · Meet Aarav in Hall 1", "Level 1 · Visit Meera's breakfast counter", "Level 1 · Give the breakfast tray to Isha",
            "Level 2 · Meet Zoya in Library Room A", "Level 2 · Find the band in Music Room B", "Level 3 · Start a friendly spar with Aarav",
            "Level 3 · Finish the spar, then talk to Aarav", "Level 4 · Collect a dinner token in the mess",
            "Level 4 · Bring dinner back to Hall 1", "Hostel legend! The Hall 1 crew celebrates."
        ][self.quest]


def draw_actor(surface, actor, hero=False):
    bob = int(math.sin((actor.x + actor.y) * .2 + pygame.time.get_ticks() * .006) * (1 if not hero else 0))
    x, y = int(actor.x), int(actor.y + bob)
    skin = (238, 176, 133)
    # shadow, sneakers, legs, torso, head, hairstyle, backpack
    pygame.draw.ellipse(surface, (8, 13, 28), rect(x - 8, y - 2, 16, 4))
    pygame.draw.rect(surface, (38, 52, 86), rect(x - 5, y - 11, 4, 10))
    pygame.draw.rect(surface, (38, 52, 86), rect(x + 1, y - 11, 4, 10))
    pygame.draw.rect(surface, (210, 235, 255), rect(x - 6, y - 2, 5, 3))
    pygame.draw.rect(surface, (210, 235, 255), rect(x + 1, y - 2, 5, 3))
    pygame.draw.rect(surface, actor.shirt, rect(x - 6, y - 19, 12, 10))
    pygame.draw.rect(surface, (25, 37, 70), rect(x - 9 if actor.direction > 0 else x + 5, y - 18, 3, 11))
    pygame.draw.rect(surface, skin, rect(x - 4, y - 27, 8, 9))
    pygame.draw.rect(surface, actor.hair, rect(x - 5, y - 29, 10, 4))
    pygame.draw.rect(surface, actor.hair, rect(x - 5, y - 26, 2, 4))
    if hero:
        # Dev's distinct blue hoodie and small silver earphone accent.
        pygame.draw.rect(surface, (132, 210, 255), rect(x - 5, y - 19, 12, 2))
        pygame.draw.rect(surface, (225, 245, 255), rect(x + actor.direction * 4, y - 24, 1, 2))
        if actor.attack_flash:
            pygame.draw.rect(surface, (238, 176, 133), rect(x + actor.direction * 7, y - 17, actor.direction * 7, 3))
    label(surface, actor.name.upper(), x, y + 4, MINT if hero else (207, 222, 255), FONT, True)


def draw_building(surface, world):
    surface.fill(SKY)
    effects = pygame.Surface((VW, VH), pygame.SRCALPHA)
    # midnight city parallax
    for i in range(19):
        h = 20 + (i * 17) % 47
        xx = i * 29 - 5
        pygame.draw.rect(surface, (10, 19, 43), rect(xx, 246 - h, 24, h))
        for yy in range(250 - h, 242, 12):
            if (i + yy) % 3 == 0: pygame.draw.rect(surface, (243, 203, 104), rect(xx + 6, yy, 3, 4))
    # stars and moon
    pygame.draw.circle(surface, (227, 240, 255), (424, 23), 13)
    pygame.draw.circle(surface, SKY, (429, 19), 12)
    for sx, sy in [(24, 18), (71, 38), (132, 15), (379, 44), (453, 54), (207, 10)]:
        pygame.draw.circle(surface, (173, 206, 255), (sx, sy), 1)
    # Slow diagonal rain and distant city haze give the exterior atmosphere.
    for drop in world.rain:
        drop[0] -= drop[2] * .35; drop[1] += drop[2] * 1.45
        if drop[1] > VH: drop[0], drop[1] = random.randrange(VW), -4
        if drop[0] < 0: drop[0] = VW
        pygame.draw.line(effects, (132, 184, 255, 80), (int(drop[0]), int(drop[1])), (int(drop[0] - 2), int(drop[1] + 5)), 1)
    # concrete shell
    pygame.draw.rect(surface, (30, 51, 89), rect(20, 22, 440, 225))
    pygame.draw.rect(surface, (68, 90, 136), rect(20, 22, 8, 225))
    pygame.draw.rect(surface, (41, 65, 108), rect(452, 22, 8, 225))
    # Three floors, each with two rooms and a hall in the centre.
    rooms = [(33, 152, 417, 48, (94, 62, 51)), (33, 93, 417, 48, (61, 82, 117)), (33, 34, 417, 48, (66, 69, 111))]
    names = [("GROUND FLOOR", "MESS · BREAKFAST / LUNCH / DINNER"), ("FLOOR 1", "HALL 1 · DEV + 4 FRIENDS"), ("FLOOR 2", "LIBRARY · STUDY / MUSIC")]
    room_labels = [("KITCHEN", "MESS HALL", "DINNER COUNTER"), ("ROOM 101", "HALL 1 · HOME", "ROOM 102"), ("LIBRARY A", "STUDY HALL", "MUSIC ROOM B")]
    for idx, (rx, ry, rw, rh, col) in enumerate(rooms):
        pygame.draw.rect(surface, col, rect(rx, ry, rw, rh))
        pygame.draw.rect(surface, (136, 164, 207), rect(rx, ry, rw, 3))
        # lighting pools
        for lx in range(rx + 27, rx + rw - 10, 74):
            pygame.draw.circle(effects, (255, 204, 111, 24), (lx, ry + 15), 22)
            pygame.draw.circle(surface, (255, 214, 123), (lx, ry + 8), 2)
            pygame.draw.rect(surface, (255, 214, 123), rect(lx - 1, ry + 10, 3, 5))
            pygame.draw.polygon(surface, (255, 211, 117), [(lx - 11, ry + 17), (lx + 11, ry + 17), (lx + 5, ry + 10), (lx - 5, ry + 10)])
        label(surface, names[idx][0], rx + 8, ry + 5, (219, 237, 255), FONT)
        label(surface, names[idx][1], rx + rw - 8, ry + rh - 11, (186, 207, 237), FONT, True)
        for divider in (174, 302):
            pygame.draw.rect(surface, (38, 57, 96), rect(divider, ry + 3, 3, rh - 5))
        for px, title in zip((91, 238, 376), room_labels[idx]):
            label(surface, title, px, ry + 20, (232, 239, 255), FONT, True)
    # Decor: windows, beds, library shelves, music gear, and a visible canteen counter.
    for wx in (54, 168, 282, 396):
        pygame.draw.rect(surface, (20, 43, 74), rect(wx, 105, 29, 20))
        pygame.draw.rect(surface, (89, 159, 219), rect(wx + 3, 108, 23, 14))
        pygame.draw.line(surface, (182, 226, 255), (wx + 14, 108), (wx + 14, 122))
    for bx in (55, 113, 322, 380):
        pygame.draw.rect(surface, (43, 37, 54), rect(bx, 68, 40, 9))
        pygame.draw.rect(surface, (203, 158, 117), rect(bx + 2, 66, 35, 6))
        pygame.draw.rect(surface, (221, 235, 251), rect(bx + 3, 63, 13, 4))
    pygame.draw.rect(surface, (86, 49, 44), rect(278, 178, 151, 15))
    pygame.draw.rect(surface, (183, 100, 72), rect(278, 175, 151, 5))
    for tx in (68, 129, 292, 353):
        pygame.draw.rect(surface, (99, 66, 48), rect(tx, 181, 32, 4))
        pygame.draw.rect(surface, (174, 129, 87), rect(tx + 12, 185, 7, 11))
    for sx in (63, 104, 345, 390):
        pygame.draw.rect(surface, (60, 40, 46), rect(sx, 49, 22, 26))
        for by, book in zip((53, 59, 66), ((239, 123, 108), (107, 206, 183), (246, 205, 95))):
            pygame.draw.rect(surface, book, rect(sx + 3, by, 16, 4))
    pygame.draw.rect(surface, (42, 33, 60), rect(372, 68, 42, 4))
    pygame.draw.circle(surface, (233, 126, 163), (385, 65), 7)
    pygame.draw.line(surface, (203, 219, 255), (400, 65), (411, 56), 2)
    # ladder with warm highlights
    for lad in world.ladders:
        pygame.draw.rect(surface, (82, 56, 47), rect(lad.x, lad.y, 3, lad.height))
        pygame.draw.rect(surface, (82, 56, 47), rect(lad.right - 3, lad.y, 3, lad.height))
        for yy in range(lad.y + 4, lad.bottom, 8): pygame.draw.rect(surface, (198, 142, 89), rect(lad.x + 2, yy, lad.width - 4, 2))
    # item glows
    for key, (ix, iy, got) in world.items.items():
        if got: continue
        color = GOLD if key in ("breakfast_tray", "dinner_token") else (132, 218, 255)
        glow = int(3 + math.sin(pygame.time.get_ticks() * .01) * 2)
        pygame.draw.circle(surface, (*color, 30), (ix, iy - 12), 11 + glow)
        pygame.draw.circle(surface, color, (ix, iy - 12), 4)
        item_names = {"breakfast_tray": "TRAY", "training_band": "BAND", "dinner_token": "TOKEN"}
        label(surface, item_names[key], ix, iy - 24, color, FONT, True)
    # Brief dust motes after jumps and landings.
    for mote in world.particles[:]:
        mote[0] += mote[2]; mote[1] += mote[3]; mote[3] += .04; mote[4] -= 1
        if mote[4] <= 0: world.particles.remove(mote); continue
        pygame.draw.rect(effects, (*mote[5], min(180, mote[4] * 13)), rect(mote[0], mote[1], 2, 2))
    surface.blit(effects, (0, 0))


def draw_hud(surface, world, player):
    # Header
    panel(surface, rect(9, 9, 184, 33))
    label(surface, "HOSTEL HEIGHTS", 16, 14, MINT, FONT_BIG)
    label(surface, "FIRST WEEK ADVENTURE", 17, 31, (163, 191, 237), FONT)
    panel(surface, rect(276, 9, 195, 34))
    label(surface, "MISSION", 299, 14, GOLD, FONT)
    label(surface, world.objective(), 299, 26, WHITE, FONT)
    # hearts
    for i in range(3):
        col = (246, 92, 117) if i < player.hearts else (69, 81, 111)
        pygame.draw.polygon(surface, col, [(18 + i*11, 53), (21 + i*11, 49), (25 + i*11, 50), (29 + i*11, 53), (23 + i*11, 60)])
    label(surface, "DEV · FLOOR " + str(max(0, min(2, int((203 - player.y) // 59) + 1))), 57, 52, (194, 217, 250), FONT)
    panel(surface, rect(300, 47, 171, 18), (12, 20, 45, 230), (87, 133, 203))
    seconds = max(0, world.mission_ticks // 60)
    label(surface, f"SCORE {world.score:04d}  ×{world.streak}  {seconds//60:02d}:{seconds%60:02d}", 309, 52, MINT if world.streak else WHITE, FONT)
    if world.message_timer > 0:
        panel(surface, rect(62, 220, 356, 39), (9, 17, 37, 238), (89, 142, 211))
        label(surface, world.message[0], 73, 227, MINT, FONT)
        label(surface, world.message[1], 73, 239, WHITE, FONT)
        world.message_timer -= 1
    near = world.nearby(player)
    if near and world.message_timer < 4:
        action = "TALK" if near[1] == "npc" else "PICK UP"
        panel(surface, rect(194, 205, 93, 15), (14, 29, 60, 230), MINT)
        label(surface, "[E] " + action, 241, 208, WHITE, FONT, True)
    if world.quest == 5:
        panel(surface, rect(173, 204, 135, 15), (66, 26, 44, 238), GOLD)
        label(surface, f"[F] FRIENDLY SPAR  {world.duel_hits}/3", 241, 207, WHITE, FONT, True)


def main():
    world, player = World(), Player()
    running = True
    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                if event.key == pygame.K_e: world.interact(player)
                if event.key == pygame.K_f: world.spar(player)
                if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP): player.jump_request = 6
        world.physics(player, pygame.key.get_pressed())
        world.update(player)
        draw_building(canvas, world)
        for npc in world.npcs: draw_actor(canvas, npc)
        draw_actor(canvas, player, True)
        draw_hud(canvas, world, player)
        pygame.transform.scale(canvas, screen.get_size(), screen)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
