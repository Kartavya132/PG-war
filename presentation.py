"""High resolution UI over an original, hand-drawn pixel hostel scene."""
import math
import pygame

SIZE = (1280, 900)
BG = (13, 22, 36)
TEXT = (235, 241, 235)
MUTED = (153, 176, 185)
GOLD = (255, 211, 118)
MINT = (105, 228, 187)


class Renderer:
    def __init__(self):
        self.frame = pygame.Surface(SIZE)
        self.scene = pygame.Surface((480, 245))
        self.font = pygame.font.SysFont('segoeui', 19)
        self.small = pygame.font.SysFont('segoeui', 15, bold=True)
        self.title = pygame.font.SysFont('segoeui', 30, bold=True)
        self.artfont = pygame.font.Font(None, 10)

    def text(self, text, xy, color=TEXT, font=None):
        self.frame.blit((font or self.font).render(text, True, color), xy)

    def wrap(self, text, xy, width, color=TEXT, font=None):
        font = font or self.font
        line, y = '', xy[1]
        for word in text.split():
            trial = (line + ' ' + word).strip()
            if line and font.size(trial)[0] > width:
                self.text(line, (xy[0], y), color, font)
                y += font.get_linesize()
                line = word
            else:
                line = trial
        self.text(line, (xy[0], y), color, font)
        return y + font.get_linesize()

    def box(self, xywh, color, border=None, radius=0):
        pygame.draw.rect(self.frame, color, xywh, border_radius=radius)
        if border:
            pygame.draw.rect(self.frame, border, xywh, 1, border_radius=radius)

    def world(self, w, p):
        s = self.scene
        def r(x, y, a, b, c):
            pygame.draw.rect(s, c, (int(x), int(y), int(a), int(b)))
        def line(a, b, c):
            pygame.draw.line(s, c, a, b)
        def plant(x, y):
            r(x-3,y-5,7,5,(157,83,58))
            for dx,dy in ((0,-10),(-3,-8),(3,-12),(1,-15)):
                pygame.draw.circle(s,(69+dx*4,154,112),(x+dx,y+dy),3)
        def window(x,y):
            r(x-2,y-2,28,25,(21,32,46)); r(x,y,24,21,(43,91,119))
            r(x+13,y+2,9,7,(78,137,153)); r(x+16,y+13,6,4,(95,151,158))
            r(x+2,y+2,8,16,(61,119,139)); r(x+11,y,2,21,(132,155,155))
            r(x,y+10,24,2,(132,155,155)); r(x-3,y+21,30,2,(188,167,129))
            r(x-5,y-1,3,23,(64,80,101)); r(x+26,y-1,3,23,(64,80,101))
        def bed(x,y,col):
            r(x,y-12,34,11,(39,27,33)); r(x+1,y-11,32,7,(212,201,171))
            r(x+12,y-10,21,6,col); r(x+2,y-10,8,4,(242,233,204))
            r(x,y-3,3,3,(111,76,58)); r(x+31,y-3,3,3,(111,76,58))
        def shelf(x,y):
            r(x,y-30,27,30,(50,36,39))
            for j in range(3):
                for k,c in enumerate(((195,106,81),(99,174,157),(213,185,111),(133,130,181))):
                    r(x+3+k*5,y-27+j*9,4,6,c)
                r(x,y-20+j*9,27,2,(130,95,67))
        for y in range(245):
            r(0,y,480,1,(16+y//22,29+y//18,49+y//14))
        pygame.draw.circle(s,(207,226,213),(451,22),9)
        pygame.draw.circle(s,(22,36,56),(455,19),8)
        for i in range(48):
            sx,sy=(i*137)%480,(i*29)%110
            if not 24<sx<456 or sy<10:
                r(sx,sy,1,1,(134,173,184))
        for i in range(17):
            h=12+(i*13)%39
            r(i*31,240-h,24,h,(20,37,49))
            for wy in range(244-h,232,8):
                if (i+wy)%3==0: r(i*31+7,wy,3,4,(185,153,104))
        # Roof, structural brick piers and a grounded foundation.
        r(20,21,440,190,(29,35,43)); r(16,19,448,4,(82,102,110))
        r(22,16,436,3,(148,159,151)); r(14,23,452,2,(12,21,31))
        for x in (20,452):
            r(x,25,8,184,(107,73,61))
            for y in range(27,209,6):
                line((x,y),(x+7,y),(60,47,46))
                r(x+(3 if y%12 else 5),y,1,5,(60,47,46))
        accents=((219,164,103),(91,186,160),(154,145,205))
        room_names=(('KITCHEN','THE MESS','PANTRY'),('ROOM 101','HALL 1 / HOME','ROOM 102'),('LIBRARY A','STUDY HALL','MUSIC B'))
        for f,base in enumerate((201,142,83)):
            top=base-50
            wall=((68,52,48),(40,65,66),(49,52,77))[f]
            r(28,top,424,50,wall)
            r(28,top,424,4,tuple(max(0,c-13) for c in wall))
            for y in range(top+6,base-5,8):
                line((29,y),(450,y),tuple(c+3 for c in wall))
            for x in range(32,450,17):
                for y in range(top+5,base-6,11):
                    r(x+(y%4),y,3,1,tuple(min(255,c+7) for c in wall))
            r(28,base-5,424,5,(64,47,43))
            r(28,base,424,3,accents[f]); r(28,base+3,424,6,(60,48,46))
            for x in range(29,450,13): r(x,base+4,1,4,(35,31,34))
            for x in (150,334):
                r(x,top,3,15,(113,103,90)) # open archways, not solid walls
                r(x-3,top+14,9,2,(148,132,102))
            for x in (53,405): window(x,top+12)
            for x in (104,198,293,370):
                r(x,top+2,1,5,(27,31,37))
                r(x-3,top+7,7,2,(211,161,85)); r(x-2,top+9,5,2,(255,228,153))
            plant(142,base); plant(438,base)
        # Mess: tiled backsplash, stove, counter, plates and table benches.
        for x in range(70,140,6):
            for y in range(169,190,6): r(x,y,5,5,(102,128,121))
        r(83,188,51,12,(109,131,129)); r(81,186,55,3,(208,213,187))
        for x in (88,104,120): r(x,184,9,2,(32,43,48))
        for x in (175,273):
            r(x,190,40,3,(185,130,78)); r(x+3,193,3,8,(100,65,49)); r(x+34,193,3,8,(100,65,49))
            r(x-3,198,47,2,(144,92,58))
            for dx in (5,19,30): r(x+dx,188,7,2,(233,225,183))
        r(365,186,56,15,(130,80,55)); r(363,183,60,3,(226,176,102))
        for x in (371,389,407): r(x,179,9,4,(206,136,67))
        # Home: bedrooms and five sleeping spots in the shared hall.
        bed(81,142,(87,149,164)); bed(365,142,(173,103,128))
        for i,x in enumerate((157,193,257,293,329)):
            bed(x,142,((102,154,157),(193,132,91),(136,122,170))[i%3])
        r(205,105,19,17,(131,91,60)); r(207,107,15,13,(220,191,130))
        for x in (209,216): r(x,109,4,5,(239,234,206))
        shelf(110,83); shelf(62,83)
        for x in (175,275):
            r(x,73,37,3,(172,120,78)); r(x+3,76,3,7,(106,72,57))
            r(x+8,70,15,3,(228,219,177))
        r(363,59,19,24,(26,28,40)); r(365,61,15,20,(73,62,88))
        pygame.draw.circle(s,(25,28,38),(372,71),6)
        pygame.draw.circle(s,(200,131,79),(418,74),6)
        r(416,60,3,15,(194,141,92)); r(415,57,5,4,(221,173,112))
        # Continuous stair shaft with a railing and visible ladder rungs.
        r(229,33,20,212,(29,40,47))
        for x in (231,246): r(x,35,2,210,(178,133,84))
        for y in range(39,245,7): r(232,y,15,2,(227,182,117))
        r(25,214,428,3,(45,64,65))
        for i in range(80):
            x=(i*41)%480
            r(x,241-(i%3),2,4,(47,100+(i%4)*9,82))
        for x in (15,465):
            for y in range(32,200,12):
                r(x,y,1,12,(51,100,75))
                r(x-2,y+3,5,3,(71,137,91))
        # Transparent light pools; the old opaque glowing circles obscured objects.
        light=pygame.Surface(s.get_size(),pygame.SRCALPHA)
        for base in (83,142,201):
            for x in (104,198,293,370):
                for radius,alpha in ((22,5),(16,7),(9,10)):
                    pygame.draw.circle(light,(255,211,130,alpha),(x,base-39),radius)
        s.blit(light,(0,0))
        for key,(x,y,got) in w.items.items():
            if got: continue
            active=key==w.target()
            color=GOLD if active else (117,157,158)
            yy=int(y-15+math.sin(w.time/14)*2)
            pygame.draw.polygon(s,color,[(x,yy-4),(x+4,yy),(x,yy+4),(x-4,yy)])
        for x,y,_,__,life,col in w.particles: r(x,y,1,1,col)
        return s

    def character_detail(self, actor, hero, left, top, scale, moving, flash):
        """Draw a higher resolution figure, aligned with the world's collision feet."""
        x, y = int(left + actor.x * scale), int(top + actor.y * scale)
        q = scale
        def box(dx, dy, width, height, color, radius=0):
            pygame.draw.rect(self.frame, color, (int(x+dx*q),int(y+dy*q),max(1,int(width*q)),max(1,int(height*q))), border_radius=radius)
        skin=(204,145,108) if actor.name in ('Aarav','Kabir') else (224,169,131)
        shade=tuple(max(0,c-34) for c in skin)
        dark=(22,30,42)
        cloth=actor.shirt
        cloth_dark=tuple(max(0,c-40) for c in cloth)
        step=math.sin(actor.walk)*2 if hero and moving else 0
        pygame.draw.ellipse(self.frame,(16,25,31),(int(x-8*q),int(y-1*q),int(16*q),int(3*q)))
        box(-4,-11+step,3.5,9-step,dark,2); box(.8,-11-step,3.5,9+step,(43,51,65),2)
        box(-5,-3+step,5,3,(198,211,209),2); box(1,-3-step,5,3,(219,225,214),2)
        box(-6,-21,12,12,dark,3); box(-5,-20,10,10,cloth,2)
        box(-5,-19,2,8,cloth_dark); box(3,-19,2,8,cloth_dark)
        box(-1,-18,1,7,tuple(min(255,c+50) for c in cloth))
        box(-7,-19,2,7,cloth_dark); box(5,-19,2,7,cloth_dark)
        box(-7,-13,2,3,shade,1); box(5,-13,2,3,skin,1)
        box(-3,-23,6,3,shade); box(-4.5,-30,9,9,skin,3)
        box(-4.5,-29,2,6,shade,2); box(2,-27,1.5,1.5,(29,36,42))
        box(1,-24,2,0.7,(125,78,68))
        box(-5,-32,10,4,actor.hair,3); box(-4,-34,8,3,actor.hair,2)
        box(-5,-30,3,3,actor.hair); box(2,-30,3,2,actor.hair)
        if hero:
            box(-4,-21,8,2,(143,211,222)); box(-2,-17,4,3,(108,177,206),1)
            if flash: box(6 if actor.direction>0 else -13,-17,7,3,skin,2)
            pygame.draw.polygon(self.frame,MINT,[(x-int(3*q),y-int(40*q)),(x+int(3*q),y-int(40*q)),(x,y-int(36*q))])

    def draw(self, w, p, screen, paused=False):
        self.frame.fill(BG)
        self.text('HOSTEL HEIGHTS', (40,20), TEXT, self.title)
        self.text('FIRST WEEK  /  THE HALL 1 CREW', (42,59), MINT, self.small)
        self.box((40,91,1200,612),(24,38,48),(63,90,96),12)
        art=self.world(w,p)
        self.frame.blit(pygame.transform.scale(art,(1200,612)),(40,91))
        # Layer detailed figures over the original pixel scene while preserving collision positions.
        for actor in w.npcs+[p]:
            self.character_detail(actor, actor is p, 40, 91, 2.5,
                                  actor is p and p.grounded and abs(p.vx)>.2, p.attack_flash)
            if actor.name==w.target():
                pygame.draw.circle(self.frame,GOLD,(int(40+actor.x*2.5),int(91+(actor.y-39)*2.5)),8)
        signs=(('KITCHEN','MESS HALL','PANTRY'),('ROOM 101','HALL 1 / HOME','ROOM 102'),('LIBRARY A','STUDY HALL','MUSIC B'))
        for f,base in enumerate((201,142,83)):
            for x,title in zip((91,287,391),signs[f]):
                width=self.small.size(title)[0]
                xx=40+int(x*2.5)-width//2
                yy=91+int((base-48)*2.5)
                self.box((xx-6,yy-2,width+12,21),(22,31,42),radius=3)
                self.text(title,(xx,yy),GOLD,self.small)
        # Names are rendered at display resolution instead of enlarging tiny glyphs.
        for actor in w.npcs:
            self.text(actor.name,(40+int(actor.x*2.5)-20,91+int(actor.y*2.5)+6),TEXT,self.small)
        target=w.target()
        location=['Hall 1','Mess hall','Hall 1','Library A','Music B','Hall 1','Hall 1','Mess hall','Hall 1','Home'][w.quest]
        self.text(f'SCORE  {w.score:04}     STREAK  +{w.streak*5}',(800,24),GOLD,self.font)
        self.text('P pause   /   R restart after completion',(800,57),MUTED,self.small)
        self.box((40,718,1200,127),(22,36,48),(52,79,91),10)
        self.text('CURRENT MISSION', (60,731),MINT,self.small)
        self.wrap(w.objective(),(60,757),365,TEXT)
        self.text(f'Destination: {location}',(60,814),GOLD,self.small)
        pygame.draw.line(self.frame,(54,77,89),(451,733),(451,831))
        if w.message_timer:
            self.text(w.message[0],(475,731),GOLD,self.small)
            self.wrap(w.message[1],(475,757),735)
        else:
            near=w.nearby(p)
            prompt='Explore the hostel. Follow the gold mission marker.'
            if near:
                prompt='E  Talk to '+near[2].name if near[1]=='npc' else 'E  Pick up '+near[2].replace('_',' ')
            if w.quest==5: prompt=f'F  Spar with Aarav  /  {w.duel_hits} of 3 practice hits'
            self.wrap(prompt,(475,749),735)
            self.text(f'Mission time: {w.mission_ticks//60}s   /   pauses while you read dialogue',(475,798),MUTED,self.small)
        self.text('A D  Move    SPACE  Jump    W S  Climb    E  Interact    F  Spar    ESC  Exit',(40,864),MUTED,self.small)
        if paused:
            veil=pygame.Surface(SIZE,pygame.SRCALPHA); veil.fill((8,16,28,190)); self.frame.blit(veil,(0,0))
            self.text('PAUSED - press P to continue',(410,424),TEXT,self.title)
        scale=min(screen.get_width()/1280,screen.get_height()/900)
        size=(max(1,int(1280*scale)),max(1,int(900*scale)))
        screen.fill(BG)
        screen.blit(pygame.transform.smoothscale(self.frame,size),((screen.get_width()-size[0])//2,(screen.get_height()-size[1])//2))

