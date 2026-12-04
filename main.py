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
screen = pygame.display.set_mode((1280, 900), pygame.RESIZABLE)
pygame.display.set_caption("Hostel Heights")
canvas = pygame.Surface((VW, VH))
clock = pygame.time.Clock()
# Bold system faces remain readable after integer scaling, while the outline gives
# the whole game a clean handheld-pixel-game look.
FONT = pygame.font.SysFont("verdana", 11, bold=True)
FONT_BIG = pygame.font.SysFont("verdana", 21, bold=True)
FONT_HUGE = pygame.font.SysFont("verdana", 32, bold=True)

SKY = (17, 29, 61)
INK = (9, 13, 30)
WHITE = (238, 246, 255)
MINT = (101, 239, 198)
GOLD = (255, 205, 97)


def rect(x, y, w, h):
    return pygame.Rect(int(x), int(y), int(w), int(h))


def label(surface, message, x, y, color=WHITE, font=FONT, center=False):
    image = font.render(message, False, color)
    shadow = font.render(message, False, INK)
    if center:
        x -= image.get_width() // 2
    surface.blit(shadow, (int(x) + 1, int(y) + 1))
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
    activity: str = "relaxing"
    home_x: float = 0


class Player(Actor):
    def __init__(self):
        super().__init__(200, 142, "Dev", (55, 127, 222), (34, 28, 38))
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
            rect(28, 201, 424, 9),
            rect(28, 142, 424, 9),         # first floor
            rect(28, 83, 424, 9),          # second floor
            rect(28, 24, 424, 9),          # rooftop / third level
            rect(20, 23, 8, 222), rect(452, 23, 8, 222),    # walls
        ]
        self.ladders = [rect(230, 60, 17, 185)]
        self.npcs = [
            Actor(177, 142, "Aarav", (245, 151, 84), (31, 24, 31)),
            Actor(263, 142, "Isha", (244, 205, 83), (36, 34, 47)),
            Actor(293, 142, "Kabir", (92, 199, 174), (24, 27, 41)),
            Actor(323, 142, "Zoya", (181, 121, 227), (45, 27, 50)),
            Actor(275, 201, "Meera", (185, 88, 108), (62, 35, 31)),
            Actor(90, 201, "Priya", (199, 122, 158), (42, 31, 38), activity="organising", home_x=90),
            Actor(390, 201, "Imran", (118, 171, 194), (36, 31, 38), activity="helping", home_x=390),
            Actor(92, 142, "Farah", (195, 165, 99), (48, 35, 42), activity="reading", home_x=92),
            Actor(397, 142, "Omar", (108, 156, 213), (35, 30, 35), activity="walking", home_x=397),
            Actor(181, 83, "Sana", (177, 128, 183), (45, 32, 38), activity="studying", home_x=181),
            Actor(287, 83, "Jai", (116, 188, 151), (30, 30, 37), activity="walking", home_x=287),
        ]
        self.area = "building"
        self.residents = {
            "third": [
                Actor(108, 201, "Mira", (119, 174, 211), (53, 39, 51), activity="reading", home_x=108),
                Actor(211, 201, "Rohan", (208, 119, 92), (42, 35, 36), activity="walking", home_x=211),
                Actor(336, 201, "Anika", (154, 128, 194), (48, 33, 42), activity="chatting", home_x=336),
                Actor(378, 201, "Sam", (103, 181, 147), (32, 31, 37), activity="chatting", home_x=378),
            ],
            "third_left": [
                Actor(130, 201, "Leena", (213, 145, 106), (42, 31, 39), activity="studying", home_x=130),
                Actor(325, 201, "Arjun", (115, 169, 204), (33, 30, 34), activity="walking", home_x=325),
            ],
            "third_right": [
                Actor(130, 201, "Diya", (194, 125, 162), (45, 32, 37), activity="tidying", home_x=130),
                Actor(338, 201, "Vik", (181, 171, 94), (37, 34, 34), activity="walking", home_x=338),
            ],
            "back": [
                Actor(145, 201, "Tara", (198, 145, 96), (46, 36, 43), activity="studying", home_x=145),
                Actor(345, 201, "Neel", (96, 151, 188), (35, 33, 41), activity="walking", home_x=345),
                Actor(278, 201, "Pavel", (151, 162, 102), (40, 35, 38), activity="tidying", home_x=278),
            ],
        }
        self.items = {
            "breakfast_tray": [310, 201, False], "training_band": [404, 83, False],
            "dinner_token": [195, 201, False],
        }
        self.quest = 0
        self.score = 0
        self.streak = 0
        self.mission_ticks = 60 * 95
        self.setbacks = 0
        self.checkpoint = (80, 201)
        self.particles = []
        self.rain = [[random.randrange(VW), random.randrange(VH), random.randrange(1, 3)] for _ in range(68)]
        self.message = ["DEV", "First day in Hall 1. Aarav is just to my left. E to talk; W/S to climb the central ladder."]
        self.message_timer = 330
        self.notice = ""
        self.time = 0
        self.duel_active = False
        self.duel_hits = 0
        self.duel_cooldown = 0
        self.clue_found = False
        self.voice = None
        self.signatures = set()
        self.board_open = False
        self.lanterns = {"back": (345,201), "building": (185,83), "third_left": (340,201)}
        self.lanterns_found = set()

    def add_message(self, speaker, words):
        self.message = [speaker, words]
        self.message_timer = 270
        if self.voice:
            self.voice.say(speaker, words)

    def award(self, amount, speaker, words):
        reward = amount + self.streak * 5
        self.score += reward
        self.streak = min(8, self.streak + 1)
        self.mission_ticks = min(60 * 99, self.mission_ticks + 60 * 13)
        # A completed task becomes a safe restart point rather than a harsh full reset.
        self.checkpoint = (self.checkpoint_for_quest()[0], self.checkpoint_for_quest()[1])
        self.add_message(speaker, words + f"  +{reward} score!")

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
        self.time += 1
        self.message_timer = max(0, self.message_timer - 1)
        if self.quest < 22 and not self.message_timer:
            self.mission_ticks -= 1
            if self.mission_ticks <= 0:
                self.setback("You lost track of time.")
        if hero.y > 258:
            hero.x, hero.y, hero.vx, hero.vy = *self.checkpoint, 0, 0
            self.setback("You took a wrong route back to the courtyard.")
        self.duel_cooldown = max(0, self.duel_cooldown - 1)
        hero.attack_flash = max(0, hero.attack_flash - 1)
        for resident in self.residents.get(self.area, []):
            if resident.activity == "walking":
                resident.x = resident.home_x + math.sin(self.time / 65 + resident.home_x) * 25
                resident.direction = 1 if math.cos(self.time / 65 + resident.home_x) > 0 else -1
            elif resident.activity == "chatting":
                resident.direction = -1 if resident.name == "Sam" else 1
                resident.x = resident.home_x + math.sin(self.time/90+resident.home_x)*3
            elif resident.activity in ("reading", "studying", "tidying"):
                resident.x = resident.home_x + math.sin(self.time/110+resident.home_x)*5
            if abs(hero.x-resident.x)<38 and abs(hero.y-resident.y)<15:
                resident.direction = 1 if hero.x>resident.x else -1
        # Everyone normally lives in Hall 1; missions briefly draw friends into other rooms.
        zoya = next(n for n in self.npcs if n.name == "Zoya")
        kabir = next(n for n in self.npcs if n.name == "Kabir")
        if self.quest == 3:
            zoya.x, zoya.y = 100, 83
        else:
            zoya.x, zoya.y = 323, 142
        if self.quest == 4:
            kabir.x, kabir.y = 385, 83
        else:
            kabir.x, kabir.y = 293, 142
        for npc in self.npcs:
            if npc.name in ("Zoya", "Kabir") and npc.y == 83:
                continue
            base = {"Aarav":177,"Isha":263,"Kabir":293,"Zoya":323,"Meera":275}.get(npc.name,npc.home_x)
            npc.x = base + math.sin(self.time/80+base)*(12 if npc.activity=="walking" else 7)
            npc.direction = 1 if math.cos(self.time/80+base)>0 else -1
            if self.area == "building" and abs(hero.x-npc.x)<38 and abs(hero.y-npc.y)<15:
                npc.direction = 1 if hero.x>npc.x else -1
        for mote in self.particles[:]:
            mote[0] += mote[2]
            mote[1] += mote[3]
            mote[3] += .04
            mote[4] -= 1
            if mote[4] <= 0:
                self.particles.remove(mote)
        if self.quest == 22 and self.time % 18 == 0 and len(self.particles)<100:
            for i in range(12):
                angle=i*math.tau/12
                self.particles.append([random.randint(75,405),random.randint(55,135),
                                       math.cos(angle)*1.5,math.sin(angle)*1.5,25,
                                       (255,205,105) if i%2 else (105,230,189)])

    def physics(self, hero, pressed):
        left = pressed[pygame.K_a] or pressed[pygame.K_LEFT]
        right = pressed[pygame.K_d] or pressed[pygame.K_RIGHT]
        vertical = int(pressed[pygame.K_s] or pressed[pygame.K_DOWN]) - int(pressed[pygame.K_w] or pressed[pygame.K_UP])
        touching_ladder = self.area == "building" and 228 <= hero.x <= 249 and 83 <= hero.y <= 245
        hero.climbing = touching_ladder and (bool(vertical) or hero.climbing)
        wanted = (-1 if left else 0) + (1 if right else 0)
        # Acceleration / friction make movement responsive without looking mechanical.
        hero.vx += wanted * .18
        hero.vx *= .74 if wanted == 0 else .92
        hero.vx = max(-1.55, min(1.55, hero.vx))
        if wanted:
            hero.direction = wanted
            hero.walk += abs(hero.vx) * .8
        if hero.climbing:
            hero.vy = vertical * 1.15
            hero.jump_request = 0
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
        # Floor slabs must never act as horizontal walls inside the ladder shaft.
        if hero.climbing and not 228 <= hero.x <= 249:
            hero.climbing = False
            for level in (83, 142, 201, 245):
                if abs(hero.y - level) < 12:
                    hero.y = level
                    hero.vy = 0
                    break
        previous_y = hero.y
        hero.y += hero.vy
        if hero.climbing:
            hero.y = max(83, min(245, hero.y))
        hero.grounded = False
        hb = hero.hitbox
        solids = self.solids if self.area == "building" else [rect(0, 201, 480, 44)]
        for ground in solids:
            # The central ladder well is open, so the player can climb between floors.
            in_ladder_well = 224 <= hero.x <= 253 and ground.width > 100
            if hero.climbing and in_ladder_well:
                continue
            crossed_top = (hero.vy >= 0 and previous_y <= ground.top <= hero.y
                           and hero.x + 5 > ground.left and hero.x - 5 < ground.right)
            if crossed_top or hb.colliderect(ground):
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
        for n in (self.npcs if self.area == "building" else self.residents[self.area]):
            candidates.append((math.hypot(hero.x - n.x, hero.y - n.y), "npc", n))
        if self.area == "building":
            for key, v in self.items.items():
                if not v[2]: candidates.append((math.hypot(hero.x - v[0], hero.y - v[1]), "item", key))
        elif self.area == "third_right" and self.quest == 11 and not self.clue_found:
            candidates.append((math.hypot(hero.x-408,hero.y-201),"item","dinner_plan"))
        elif self.area == "back" and self.quest == 16:
            candidates.append((math.hypot(hero.x-224,hero.y-201),"item","noticeboard"))
        if self.quest == 19 and self.area in self.lanterns and self.area not in self.lanterns_found:
            lx,ly=self.lanterns[self.area]
            candidates.append((math.hypot(hero.x-lx,hero.y-ly),"item","festival_lantern"))
        if self.quest == 21 and self.area == "third":
            candidates.append((math.hypot(hero.x-238,hero.y-201),"item","beacon"))
        candidates.sort(key=lambda a: a[0])
        candidates = [c for c in candidates if c[0] < 28]
        # Prefer the active objective when an NPC stands beside a collectible.
        target = self.target()
        for c in candidates:
            name = c[2].name if c[1] == "npc" else c[2]
            if name == target or (self.quest == 19 and name == "festival_lantern"):
                return c
        return candidates[0] if candidates else None

    def door(self, hero):
        if self.area == "third" and hero.x > 300:
            self.area = "third_right"
            hero.x, hero.y, hero.vx, hero.vy = 55, 201, 0, 0
            self.add_message("ROOM 302", "Diya and Vik share this room. Search the shelves for the dinner plan.")
            return
        if self.area == "third" and 85 < hero.x < 165:
            self.area = "third_left"
            hero.x, hero.y, hero.vx, hero.vy = 55, 201, 0, 0
            self.add_message("ROOM 301", "Leena and Arjun live here. Their study corner is always busy.")
            return
        if self.area != "building":
            if hero.x < 76:
                old = self.area
                self.area = "third" if old in ("third_left", "third_right") else "building"
                hero.x, hero.y = ((120,201) if old == "third_left" else (360,201)) if self.area == "third" else ((91,142) if old == "back" else (410,83))
                hero.vx = hero.vy = 0
                self.add_message("DEV", "Back in the main hostel. The other residents have their own routines.")
            else:
                self.add_message("DOOR", "The exit is on the left. Walk up to it and press Q.")
            return
        if abs(hero.x - 87) < 25 and abs(hero.y - 142) < 22:
            self.area = "back"
            self.add_message("HALL 1 BACK ROOM", "A quiet extra room behind the hall. Tara studies here, and Neel checks the shelves.")
        elif abs(hero.x - 410) < 28 and abs(hero.y - 83) < 22:
            self.area = "third"
            self.add_message("THIRD FLOOR", "Mira, Rohan, Anika, and Sam live up here. Explore their rooms and shared hall.")
        else:
            self.add_message("DOOR", "Find the lit Q door in Hall 1 or at the top-right stair landing.")
            return
        hero.x, hero.y, hero.vx, hero.vy = 55, 201, 0, 0

    def target(self):
        return ["Aarav", "breakfast_tray", "Isha", "Zoya", "training_band",
                "Aarav", "Aarav", "dinner_token", "Aarav", "Mira", "Rohan",
                "dinner_plan", "Meera", "Aarav", "Priya", None,
                "noticeboard", "Priya", "Aarav", None, "Priya", "beacon", None][self.quest]

    def interact(self, hero):
        near = self.nearby(hero)
        if not near: return
        _, kind, target = near
        if target == "festival_lantern" and self.quest == 19:
            self.lanterns_found.add(self.area)
            if len(self.lanterns_found) == 3:
                self.quest = 20
                self.award(125,"LANTERN RELAY","All three lanterns collected! Return to Priya in the mess.")
            else:
                self.award(55,"LANTERN RELAY",f"Lantern {len(self.lanterns_found)}/3! Search another area.")
            return
        if target == "beacon" and self.quest == 21:
            self.quest = 22
            self.award(200,"FESTIVAL FINALE","The beacon lights up! Every floor joins the celebration.")
            return
        if target == "noticeboard" and self.area == "back" and self.quest == 16:
            self.board_open = True
            self.add_message("NOTICEBOARD", "Three lanterns, one answer. Press 1, 2, or 3 to choose the middle lantern.")
            return
        if target == "dinner_plan" and self.area == "third_right" and self.quest == 11:
            self.clue_found = True
            self.quest = 12
            self.award(90,"DEV","Found it! The dinner plan was tucked behind the bookshelf. Take it to Meera.")
            return
        if self.area != "building":
            lines = {
                "Mira": "I'm reading before dinner. The library downstairs has great books.",
                "Rohan": "I stretch my legs between study sessions. This floor has the best view.",
                "Anika": "Sam and I are planning a board-game night. Come visit anytime.",
                "Sam": "I'll bring snacks! People from every floor are welcome.",
                "Tara": "This is our quiet study corner. You can take a break here too.",
                "Neel": "I keep the spare books and games tidy in this room.",
                "Leena": "I am finishing homework. Arjun is practising for the quiz.",
                "Arjun": "The study table is free if you need it.",
                "Diya": "Someone mixed up the dinner plan. Look by the shelf at the far end.",
                "Vik": "I saw the plan beside our bookshelf. Bring it back to Meera.",
                "Pavel": "I keep the board tidy. The middle lantern is our festival symbol.",
            }
            if target.name in ("Tara", "Leena") and self.quest == 15:
                self.collect_signature(target.name)
                return
            if target.name == "Mira" and self.quest == 9:
                self.quest = 10
                self.award(55, "MIRA", "The dinner plan vanished! Rohan saw someone carry it toward Room 302.")
                return
            if target.name == "Rohan" and self.quest == 10:
                self.quest = 11
                self.award(65, "ROHAN", "I found a clue near the window. Search the far shelf in Room 302.")
                return
            self.add_message(target.name.upper(), lines[target.name])
            return
        if kind == "item":
            required = {"breakfast_tray": 1, "training_band": 4, "dinner_token": 7}[target]
            if self.quest != required:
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
        if target.name == "Priya":
            if self.quest == 14:
                self.quest = 15
                self.award(75,"PRIYA","Help set up our floor festival. Find Tara, Leena, and Imran in any order for three clues.")
            elif self.quest == 17:
                self.quest = 18
                self.award(100,"PRIYA","You solved the puzzle! Ask Aarav to start the lantern relay.")
            elif self.quest == 20:
                self.quest = 21
                self.award(120,"PRIYA","Great teamwork! The final beacon is in the third-floor hall. Go light it!")
            else:
                self.add_message("PRIYA","The festival brings every floor together. Keep looking for your current clue.")
            return
        if target.name == "Imran" and self.quest == 15:
            self.collect_signature("Imran")
            return
        if target.name in ("Imran","Farah","Omar","Sana","Jai"):
            lines={"Imran":"I help in the mess. The festival setup needs every floor.",
                   "Farah":"I am borrowing a book before the evening games.",
                   "Omar":"I keep moving between the rooms to check on everyone.",
                   "Sana":"The study hall is a good place to plan a puzzle.",
                   "Jai":"I am practising a tune for the festival."}
            self.add_message(target.name.upper(),lines[target.name])
            return
        if target.name == "Aarav":
            if self.quest == 0:
                self.quest = 1
                self.award(30, "AARAV ↔ DEV", "AARAV: Welcome to Hall 1! Start at the breakfast counter downstairs.")
            elif self.quest == 2:
                self.add_message("AARAV", "Isha is waiting for that tray, on the other side of our hall.")
            elif self.quest == 5:
                self.add_message("AARAV", "Ready for a friendly three-hit spar? Press F near me—no grudges, just practice!")
            elif self.quest == 6:
                self.quest = 7
                self.award(110, "AARAV ↔ DEV", "AARAV: Great spar! We are friends first. Now grab dinner tokens from the mess.")
            elif self.quest == 8:
                self.quest = 9
                self.award(100, "AARAV", "Dinner is ready, but the plan is missing. Ask Mira on the third floor!")
            elif self.quest == 13:
                self.quest = 14
                self.award(180, "HALL 1 CREW", "Mystery solved! Everyone shares dinner and ends the day together.")
            elif self.quest == 18:
                self.quest = 19
                self.award(65,"AARAV","Lantern relay! Find one in our study hall, one in the back room, and one in Room 301.")
            else:
                self.add_message("AARAV", "Hall 1 is home. Every mission starts with your crew.")
        elif target.name == "Meera":
            if self.quest == 1: self.add_message("MEERA", "Breakfast is ready. Your glowing tray is beside the canteen counter.")
            elif self.quest == 7: self.add_message("MEERA", "Dinner token is at the right counter. Your hall is waiting!")
            elif self.quest == 12:
                self.quest = 13
                self.award(125, "MEERA", "You found the dinner plan! Tell Aarav the feast is back on.")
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

    def collect_signature(self, name):
        if name not in self.signatures:
            self.signatures.add(name)
            clue={"Tara":"Look in the back room for the board.",
                  "Leena":"The answer is between the first and third lantern.",
                  "Imran":"Our festival colour is gold."}[name]
            if len(self.signatures)==3:
                self.quest=16
                self.award(105,name.upper(),clue+" All three clues found! Return to the back room board.")
            else:
                self.award(35,name.upper(),clue+f" Clues: {len(self.signatures)}/3.")
        else:
            self.add_message(name.upper(),"You already have my clue. Find the other residents.")

    def choose_lantern(self, number):
        if self.quest!=16 or not self.board_open or self.area!="back":
            return
        self.board_open=False
        if number==2:
            self.quest=17
            self.award(130,"DEV","The middle lantern lights up! Go tell Priya at the ground-floor mess.")
        else:
            self.score=max(0,self.score-10)
            self.add_message("BOARD","That lantern stays dark. Think about Leena's clue and try again. -10 score.")

    def spar(self, hero):
        if self.area != "building":
            self.add_message("PRACTICE", "Aarav is in the first-floor hall.")
            return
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
            "Level 4 · Bring dinner back to Hall 1", "Level 5 · Ask Mira on floor 3",
            "Level 5 · Follow Rohan's clue", "Level 5 · Search Room 302",
            "Level 6 · Return the plan to Meera", "Level 6 · Tell Aarav dinner is saved",
            "Level 7 · Ask Priya about the festival", "Level 7 · Collect Tara, Leena and Imran's clues",
            "Level 8 · Solve the back-room lantern board", "Level 8 · Tell Priya the puzzle is solved",
            "Level 9 · Ask Aarav to start the relay", "Level 9 · Find three lanterns across the hostel",
            "Level 10 · Return the lanterns to Priya", "Level 10 · Light the third-floor beacon",
            "Hostel legend! Festival night begins."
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
    pygame.draw.rect(surface, (16, 23, 47), rect(x - 7, y - 20, 14, 12))
    pygame.draw.rect(surface, actor.shirt, rect(x - 6, y - 19, 12, 10))
    pygame.draw.rect(surface, tuple(min(255, c + 34) for c in actor.shirt), rect(x - 5, y - 18, 3, 7))
    pygame.draw.rect(surface, (25, 36, 69), rect(x - 6, y - 10, 12, 2))
    pygame.draw.rect(surface, (25, 37, 70), rect(x - 9 if actor.direction > 0 else x + 5, y - 18, 3, 11))
    pygame.draw.rect(surface, skin, rect(x - 4, y - 27, 8, 9))
    pygame.draw.rect(surface, actor.hair, rect(x - 5, y - 29, 10, 4))
    pygame.draw.rect(surface, actor.hair, rect(x - 5, y - 26, 2, 4))
    pygame.draw.rect(surface, (29, 39, 66), rect(x + actor.direction * 2, y - 24, 2, 1))
    if hero:
        # Dev's distinct blue hoodie and small silver earphone accent.
        pygame.draw.rect(surface, (132, 210, 255), rect(x - 5, y - 19, 12, 2))
        pygame.draw.rect(surface, (225, 245, 255), rect(x + actor.direction * 4, y - 24, 1, 2))
        if actor.attack_flash:
            arm = rect(x + 7, y - 17, 7, 3) if actor.direction > 0 else rect(x - 14, y - 17, 7, 3)
            pygame.draw.rect(surface, (238, 176, 133), arm)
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
    # Brick texture and climbing plants stop the building from reading as a flat box.
    for by in range(29, 242, 9):
        offset = 0 if (by // 9) % 2 else 9
        for bx in range(29 - offset, 452, 18):
            pygame.draw.line(surface, (49, 72, 113), (bx, by), (bx + 12, by), 1)
    for vx in (24, 449):
        for vy in range(43, 224, 17):
            pygame.draw.line(surface, (45, 128, 102), (vx, vy), (vx + (3 if vx < 100 else -3), vy + 13), 1)
            pygame.draw.circle(surface, (78, 178, 127), (vx + (3 if vx < 100 else -3), vy + 8), 2)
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
        # Floorboards and a gentle coloured rim distinguish each playable level.
        accent = ((224, 150, 93), (104, 208, 187), (171, 139, 239))[idx]
        pygame.draw.line(surface, accent, (rx + 2, ry + rh - 3), (rx + rw - 2, ry + rh - 3), 1)
        for fx in range(rx + 4, rx + rw - 4, 16):
            pygame.draw.line(surface, tuple(max(0, c - 16) for c in col), (fx, ry + rh - 8), (fx + 10, ry + rh - 8), 1)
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
    # Food covers, menu lights and steaming bowls make the ground-floor mess feel alive.
    for bowl_x, bowl_col in ((300, (247, 181, 93)), (325, (139, 220, 180)), (350, (241, 107, 121))):
        pygame.draw.ellipse(surface, bowl_col, rect(bowl_x, 172, 11, 5))
        pygame.draw.line(effects, (255, 245, 213, 95), (bowl_x + 5, 169), (bowl_x + 3, 161), 1)
    pygame.draw.rect(surface, (35, 24, 48), rect(53, 165, 73, 13))
    label(surface, "MENU  B/L/D", 89, 167, GOLD, FONT, True)
    # Hall 1 gets a couch, noticeboard and potted plant—the shared home base.
    pygame.draw.rect(surface, (63, 45, 91), rect(202, 128, 58, 9))
    pygame.draw.rect(surface, (125, 89, 171), rect(205, 124, 52, 6))
    pygame.draw.rect(surface, (103, 70, 48), rect(270, 130, 9, 8))
    pygame.draw.circle(surface, (75, 183, 121), (274, 126), 6)
    pygame.draw.rect(surface, (89, 65, 47), rect(168, 112, 20, 18))
    pygame.draw.rect(surface, (239, 207, 119), rect(170, 114, 16, 14))
    label(surface, "QUESTS", 178, 117, (80, 63, 54), FONT, True)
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
    panel(surface, rect(9, 9, 202, 35), (10, 22, 51, 238), (104, 186, 239))
    label(surface, "HOSTEL HEIGHTS", 16, 14, MINT, FONT_BIG)
    label(surface, "FIRST WEEK ADVENTURE", 17, 31, (163, 191, 237), FONT)
    panel(surface, rect(252, 9, 219, 35), (10, 22, 51, 238), (238, 185, 99))
    label(surface, "MISSION", 299, 14, GOLD, FONT)
    label(surface, world.objective(), 261, 27, WHITE, FONT)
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
    from presentation import Renderer
    from voice import Voice
    renderer = Renderer()
    world, player = World(), Player()
    world.voice = Voice()
    running = True
    paused = False
    accumulator = 0.0
    while running:
        dt = min(clock.tick(60) / 1000, .1)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                if event.key == pygame.K_p: paused = not paused
                if event.key == pygame.K_v and world.voice:
                    world.voice.enabled = not world.voice.enabled
                if event.key == pygame.K_r and world.quest == 22:
                    world, player = World(), Player()
                    world.voice = Voice()
                if not paused:
                    if event.key == pygame.K_e: world.interact(player)
                    if event.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                        world.choose_lantern(event.key-pygame.K_0)
                    if event.key == pygame.K_q: world.door(player)
                    if event.key == pygame.K_f: world.spar(player)
                    if event.key == pygame.K_SPACE: player.jump_request = 6
        if not paused:
            accumulator += dt
            while accumulator >= 1 / 60:
                world.physics(player, pygame.key.get_pressed())
                world.update(player)
                accumulator -= 1 / 60
        else:
            accumulator = 0
        renderer.draw(world, player, screen, paused)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
