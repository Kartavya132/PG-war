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

    def annex(self, w):
        """A wider-feeling indoor area with three distinct play spaces."""
        s=self.scene
        s.fill((21,34,49))
        third=w.area.startswith('third')
        wall=(54,61,87) if third else (56,69,67)
        trim=(174,142,198) if third else (104,199,169)
        pygame.draw.rect(s,wall,(19,29,442,173))
        # The room is still a side-view playfield; these returns suggest depth.
        pygame.draw.polygon(s,tuple(max(0,c-25) for c in wall),
                            [(19,29),(34,38),(34,174),(19,201)])
        pygame.draw.polygon(s,tuple(max(0,c-14) for c in wall),
                            [(462,29),(447,38),(447,174),(462,201)])
        pygame.draw.line(s,tuple(min(255,c+25) for c in wall),(35,38),(446,38),2)
        for y in range(34,197,13):
            pygame.draw.line(s,tuple(min(255,c+6) for c in wall),(35,y),(446,y),1)
        for x in range(22,460,20):
            pygame.draw.line(s,tuple(min(255,c-13) for c in wall),(x,196),(x+11,196),1)
        pygame.draw.rect(s,(31,41,51),(18,198,444,47))
        floor_back=(72,68,83) if third else (64,82,77)
        floor_front=(42,45,60) if third else (39,53,54)
        pygame.draw.polygon(s,floor_back,[(35,172),(446,172),(462,198),(19,198)])
        for yy in range(175,199):
            t=(yy-175)/24
            color=tuple(int(a+(b-a)*t) for a,b in zip(floor_back,floor_front))
            pygame.draw.line(s,color,(int(35-16*t),yy),(int(446+16*t),yy))
        for x in range(29,463,37):
            pygame.draw.line(s,(34,42,52),(240+(x-240)*.77,173),(x,198),1)
        for yy in (180,190,197):
            pygame.draw.line(s,(91,90,99) if third else (81,105,94),
                             (int(35-(yy-172)*.62),yy),(int(446+(yy-172)*.62),yy),1)
        pygame.draw.rect(s,trim,(18,198,444,3))
        pygame.draw.rect(s,(25,33,43),(18,201,444,8))
        pygame.draw.line(s,(112,113,114),(19,202),(461,202))
        for x in (163,318):
            pygame.draw.rect(s,(121,116,126),(x,29,3,21))
            pygame.draw.rect(s,(160,155,155),(x-3,48,9,3))
        pygame.draw.rect(s,(20,30,40),(25,154,29,45))
        pygame.draw.rect(s,(184,148,94),(48,160,3,29))
        for x in (130,340):
            pygame.draw.rect(s,(23,32,45),(x-27,63,54,66))
            pygame.draw.polygon(s,(52,67,80),[(x-27,63),(x-23,66),(x-23,124),(x-27,129)])
            pygame.draw.polygon(s,(105,116,117),[(x+23,66),(x+27,63),(x+27,129),(x+23,124)])
            pygame.draw.rect(s,(62,115,141),(x-19,70,38,48))
            pygame.draw.line(s,(167,197,199),(x,70),(x,118),2)
            pygame.draw.line(s,(167,197,199),(x-19,95),(x+19,95),2)
            pygame.draw.rect(s,(183,164,127),(x-25,122,50,4))
        for x in (181,279):
            pygame.draw.ellipse(s,(28,33,43),(x-23,194,46,5))
            pygame.draw.rect(s,(101,72,65),(x-20,178,40,3))
            pygame.draw.rect(s,(134,95,69),(x-16,181,3,18))
            pygame.draw.rect(s,(134,95,69),(x+13,181,3,18))
            pygame.draw.polygon(s,(227,211,176),[(x-19,175),(x+17,175),(x+21,180),(x-21,180)])
            pygame.draw.line(s,(251,232,191),(x-18,175),(x+16,175))
        if third:
            for x in (68,395):
                pygame.draw.rect(s,(42,41,58),(x-15,159,31,35))
                for y in (162,173,184):
                    for dx,col in ((-10,(221,132,113)),(-2,(112,200,176)),(6,(218,195,114))):
                        pygame.draw.rect(s,col,(x+dx,y,5,8))
            pygame.draw.rect(s,(93,72,123),(215,160,49,29))
            pygame.draw.rect(s,(174,137,196),(219,158,42,7))
            if w.area=='third_left':
                for x in (82,355):
                    pygame.draw.rect(s,(55,43,61),(x-28,177,56,19))
                    pygame.draw.rect(s,(201,187,170),(x-25,176,51,7))
                    pygame.draw.rect(s,(108,137,179),(x-9,178,31,6))
                pygame.draw.rect(s,(128,94,66),(216,148,62,10))
                for x in (224,242,260):
                    pygame.draw.rect(s,(228,214,179),(x,145,13,4))
            elif w.area=='third_right':
                pygame.draw.rect(s,(98,75,91),(201,169,61,24))
                pygame.draw.rect(s,(155,123,147),(205,166,53,8))
                for x in (71,380):
                    pygame.draw.rect(s,(77,58,65),(x-18,151,36,41))
                    for yy in (157,168,179):
                        pygame.draw.rect(s,(181,161,111),(x-13,yy,26,3))
        else:
            for x in (90,374):
                pygame.draw.rect(s,(55,45,55),(x-26,183,52,12))
                pygame.draw.rect(s,(157,173,168),(x-23,181,46,7))
                pygame.draw.rect(s,(124,164,169),(x-5,182,27,6))
            pygame.draw.rect(s,(139,101,69),(209,133,58,43))
            for y in (139,151,163):
                pygame.draw.line(s,(211,168,111),(213,y),(263,y),2)
            if w.quest>=15:
                for x in (221,237,253):
                    pygame.draw.circle(s,(245,206,112) if w.quest>=17 and x==237 else (101,114,119),(x,142),4)
        for x in (83,205,325,424):
            flicker=int(3+math.sin(w.time/12+x)*1)
            pygame.draw.circle(s,(255,221,161),(x,49),flicker)
            glow=pygame.Surface(s.get_size(),pygame.SRCALPHA)
            pygame.draw.circle(glow,(255,206,119,16),(x,55),31)
            s.blit(glow,(0,0))
        for resident in w.residents[w.area]:
            pygame.draw.ellipse(s,(24,30,38),(int(resident.x)-8,198,17,3))
        if w.area=='third_right' and not w.clue_found:
            pygame.draw.rect(s,(220,181,111),(403,184,10,8))
            pygame.draw.rect(s,(249,225,160),(405,184,7,2))
        if w.quest==21 and w.area=='third':
            pygame.draw.rect(s,(111,79,58),(231,177,15,22))
            pygame.draw.circle(s,GOLD,(238,174),6)
        return s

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
            r(x-4,y-4,32,29,(20,27,37))
            pygame.draw.polygon(s,(94,90,87),[(x-4,y-4),(x,y),(x,y+21),(x-4,y+25)])
            pygame.draw.polygon(s,(137,127,109),[(x+24,y),(x+28,y-4),(x+28,y+25),(x+24,y+21)])
            r(x-2,y-2,28,25,(21,32,46)); r(x,y,24,21,(43,91,119))
            r(x+13,y+2,9,7,(78,137,153)); r(x+16,y+13,6,4,(95,151,158))
            r(x+2,y+2,8,16,(61,119,139)); r(x+11,y,2,21,(132,155,155))
            r(x,y+10,24,2,(132,155,155)); r(x-3,y+21,30,2,(188,167,129))
            r(x-5,y-1,3,23,(64,80,101)); r(x+26,y-1,3,23,(64,80,101))
        def bed(x,y,col):
            pygame.draw.ellipse(s,(24,27,34),(x-3,y-3,41,5))
            r(x,y-12,34,11,(39,27,33)); r(x+1,y-11,32,7,(212,201,171))
            r(x+12,y-10,21,6,col); r(x+2,y-10,8,4,(242,233,204))
            pygame.draw.polygon(s,tuple(max(0,c-38) for c in col),
                                [(x+12,y-4),(x+33,y-4),(x+33,y-1),(x+12,y-1)])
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
        # Vary window lights and the roof line over time.
        for i in range(10):
            xx=i*49+13
            yy=229-(i*17)%35
            if (i+w.time//180)%4:
                r(xx,yy,3,4,(243,191,103))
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
            # Inset back wall, side returns, and a floor that recedes behind the actors.
            r(39,top+5,402,base-top-18,tuple(min(255,c+5) for c in wall))
            pygame.draw.polygon(s,tuple(max(0,c-23) for c in wall),
                                [(28,top),(39,top+5),(39,base-13),(28,base)])
            pygame.draw.polygon(s,tuple(max(0,c-12) for c in wall),
                                [(452,top),(441,top+5),(441,base-13),(452,base)])
            line((39,top+5),(441,top+5),tuple(min(255,c+23) for c in wall))
            for y in range(top+6,base-5,8):
                line((40,y),(440,y),tuple(c+3 for c in wall))
            for x in range(32,450,17):
                for y in range(top+5,base-6,11):
                    if 40<x<438: r(x+(y%4),y,3,1,tuple(min(255,c+7) for c in wall))
            floor_top=((129,87,63),(76,109,101),(91,85,121))[f]
            pygame.draw.polygon(s,floor_top,[(39,base-13),(441,base-13),(452,base),(28,base)])
            for yy in (base-10,base-6,base-2):
                spread=(yy-(base-13))/13
                line((int(39-11*spread),yy),(int(441+11*spread),yy),
                     tuple(max(0,c-20) for c in floor_top))
            for x in range(39,442,24):
                line((x,base-13),(int(240+(x-240)*1.05),base),
                     tuple(max(0,c-32) for c in floor_top))
            r(28,base,424,2,accents[f])
            r(28,base+2,424,7,tuple(max(0,c-45) for c in floor_top))
            line((28,base+3),(452,base+3),tuple(min(255,c+18) for c in floor_top))
            for x in range(29,450,13): r(x,base+5,1,4,(35,31,34))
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
        # Decorative paper bunting appears as the festival story advances.
        if w.quest>=14:
            for floor in (85,144,203):
                pygame.draw.line(s,(205,186,147),(31,floor-44),(449,floor-44),1)
                for x in range(38,447,22):
                    hue=((235,152,106),(111,206,178),(162,153,224))[(x//22)%3]
                    pygame.draw.polygon(s,hue,[(x,floor-44),(x+10,floor-44),(x+5,floor-37)])
        if w.quest==22:
            for i in range(16):
                xx=(i*73+w.time//4)%440+20
                yy=(i*41+w.time//7)%175+27
                r(xx,yy,2,2,((255,211,117),(118,234,195),(192,159,244))[i%3])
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
        # Collar, sleeve and hair highlights add depth while preserving readable silhouettes.
        box(-2,-21,4,2,(229,221,193),1)
        box(-5,-33,4,1,tuple(min(255,c+32) for c in actor.hair))
        box(-6,-18,1,6,tuple(min(255,c+25) for c in cloth))
        box(6,-18,1,6,cloth_dark)
        if hero:
            box(-4,-21,8,2,(143,211,222)); box(-2,-17,4,3,(108,177,206),1)
            if flash: box(6 if actor.direction>0 else -13,-17,7,3,skin,2)
            pygame.draw.polygon(self.frame,MINT,[(x-int(3*q),y-int(40*q)),(x+int(3*q),y-int(40*q)),(x,y-int(36*q))])

    def draw(self, w, p, screen, paused=False):
        self.frame.fill(BG)
        self.text('HOSTEL HEIGHTS', (40,20), TEXT, self.title)
        self.text('FIRST WEEK  /  THE HALL 1 CREW', (42,59), MINT, self.small)
        self.box((40,91,1200,612),(24,38,48),(63,90,96),12)
        art=self.world(w,p) if w.area=='building' else self.annex(w)
        self.frame.blit(pygame.transform.scale(art,(1200,612)),(40,91))
        if w.quest==19 and w.area in w.lanterns and w.area not in w.lanterns_found:
            lx,ly=w.lanterns[w.area]
            cx,cy=40+int(lx*2.5),91+int((ly-16+math.sin(w.time/12)*2)*2.5)
            glow=pygame.Surface((100,100),pygame.SRCALPHA)
            pygame.draw.circle(glow,(255,199,90,45),(50,50),44)
            self.frame.blit(glow,(cx-50,cy-50))
            pygame.draw.polygon(self.frame,GOLD,[(cx,cy-13),(cx+11,cy),(cx,cy+13),(cx-11,cy)])
            self.text('E  LANTERN',(cx-42,cy-39),TEXT,self.small)
        if w.quest==21 and w.area=='third':
            self.text('E  LIGHT BEACON',(595,463),GOLD,self.small)
        residents=w.npcs if w.area=='building' else w.residents[w.area]
        for actor in residents+[p]:
            self.character_detail(actor, actor is p, 40, 91, 2.5,
                                  actor is p and p.grounded and abs(p.vx)>.2, p.attack_flash)
            if w.area=='building' and actor.name==w.target():
                pygame.draw.circle(self.frame,GOLD,(int(40+actor.x*2.5),int(91+(actor.y-39)*2.5)),8)
        if w.area=='building':
            signs=(('KITCHEN','MESS HALL','PANTRY'),('ROOM 101','HALL 1 / HOME','ROOM 102'),('LIBRARY A','STUDY HALL','MUSIC B'))
            for f,base in enumerate((201,142,83)):
                for x,title in zip((91,287,391),signs[f]):
                    width=self.small.size(title)[0]
                    xx=40+int(x*2.5)-width//2
                    yy=91+int((base-48)*2.5)
                    self.box((xx-6,yy-2,width+12,21),(22,31,42),radius=3)
                    self.text(title,(xx,yy),GOLD,self.small)
            for x,y,title in ((87,142,'Q  BACK ROOM'),(410,83,'Q  FLOOR 3')):
                xx,yy=40+int(x*2.5),91+int((y-13)*2.5)
                self.box((xx-45,yy-17,90,20),(43,73,67),MINT,3)
                self.text(title,(xx-39,yy-15),TEXT,self.small)
        else:
            name={'third':'FLOOR 3  /  RESIDENTS','third_left':'FLOOR 3  /  ROOM 301',
                  'third_right':'FLOOR 3  /  ROOM 302','back':'HALL 1  /  BACK ROOM'}[w.area]
            self.box((87,210,310,34),(21,36,49),MINT,4)
            self.text(name,(101,215),TEXT,self.font)
            self.text('Q  EXIT',(96,563),GOLD,self.font)
            areas=('ROOM 301','COMMON HALL','ROOM 302') if w.area=='third' else ('STUDY NOOK','SHARED ROOM','GAME SHELF') if w.area=='back' else ('SLEEPING AREA','SHARED DESK','BOOKSHELF')
            for x,area_name in zip((102,640,1025),areas):
                self.text(area_name,(x,262),MUTED,self.small)
            if w.area=='third':
                self.text('Q ENTER',(267,559),GOLD,self.small)
                self.text('Q ENTER',(973,559),GOLD,self.small)
            if w.area=='third_right' and w.quest==11 and not w.clue_found:
                self.text('E  DINNER PLAN',(1010,538),GOLD,self.small)
            if w.area=='back' and w.quest==16:
                self.text('E  BOARD  /  THEN 1, 2 OR 3',(546,527),GOLD,self.small)
        # Names are rendered at display resolution instead of enlarging tiny glyphs.
        for actor in residents:
            self.text(actor.name,(40+int(actor.x*2.5)-20,91+int(actor.y*2.5)+6),TEXT,self.small)
            if w.area!='building':
                self.text(actor.activity,(40+int(actor.x*2.5)-27,91+int(actor.y*2.5)+27),MUTED,self.small)
        target=w.target()
        location=['Hall 1','Mess hall','Hall 1','Library A','Music B','Hall 1','Hall 1','Mess hall','Hall 1',
                  'Floor 3 hall','Floor 3 hall','Room 302','Mess hall','Hall 1','Mess hall',
                  'Back room, Room 301, mess','Back room','Mess hall','Hall 1',
                  'Study hall, back room, Room 301','Mess hall','Floor 3 hall','Festival!'][w.quest]
        self.text(f'SCORE  {w.score:04}     STREAK  +{w.streak*5}',(800,24),GOLD,self.font)
        rank=('New resident','Helpful neighbour','Hall regular','Hostel legend')[min(3,w.quest//5)]
        self.text(f'RANK  {rank}   /   LEVEL {min(10,w.quest//2+1)}',(410,31),MINT,self.small)
        self.text('P pause   /   R restart after completion',(800,57),MUTED,self.small)
        self.box((40,718,1200,127),(22,36,48),(52,79,91),10)
        self.text('CURRENT MISSION', (60,731),MINT,self.small)
        self.wrap(w.objective(),(60,757),365,TEXT)
        self.text(f'Destination: {location}',(60,814),GOLD,self.small)
        if w.quest==15:
            self.text('Clues: '+', '.join(sorted(w.signatures))+'  ('+str(len(w.signatures))+'/3)',(475,798),GOLD,self.small)
        if w.quest==19:
            self.text('Lanterns: '+str(len(w.lanterns_found))+'/3  ·  Any order',(475,798),GOLD,self.small)
        if w.area!='building':
            self.text('Exploring '+('Floor 3' if w.area.startswith('third') else 'the back room')+' · Q at left exit',(475,816),MINT,self.small)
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
        self.text('A D  Move    SPACE  Jump    W S  Climb    E  Talk    Q  Doors    F  Spar    V  Voice    ESC  Exit',(40,864),MUTED,self.small)
        if paused:
            veil=pygame.Surface(SIZE,pygame.SRCALPHA); veil.fill((8,16,28,190)); self.frame.blit(veil,(0,0))
            self.text('PAUSED - press P to continue',(410,424),TEXT,self.title)
        scale=min(screen.get_width()/1280,screen.get_height()/900)
        size=(max(1,int(1280*scale)),max(1,int(900*scale)))
        screen.fill(BG)
        screen.blit(pygame.transform.smoothscale(self.frame,size),((screen.get_width()-size[0])//2,(screen.get_height()-size[1])//2))
