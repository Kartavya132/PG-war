"""Regression checks for traversal, mission sequencing, and rendering."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from collections import defaultdict
import pygame
import main
from presentation import Renderer


class GameTests(unittest.TestCase):
    def test_ladder_round_trip_and_exit(self):
        w, p = main.World(), main.Player()
        p.x, p.y = 238, 245
        for _ in range(160): w.physics(p, defaultdict(bool, {pygame.K_w: True}))
        self.assertEqual(p.y, 83)
        self.assertAlmostEqual(p.x, 238)
        for _ in range(160): w.physics(p, defaultdict(bool, {pygame.K_s: True}))
        self.assertEqual(p.y, 245)
        p.x, p.y = 238, 142
        for _ in range(40): w.physics(p, defaultdict(bool, {pygame.K_d: True}))
        self.assertGreater(p.x, 255)
        self.assertEqual(p.y, 142)

    def test_jump_and_landing(self):
        w,p=main.World(),main.Player()
        for _ in range(3): w.physics(p,defaultdict(bool))
        p.jump_request=6
        w.physics(p,defaultdict(bool))
        self.assertLess(p.y,142)
        for _ in range(100): w.physics(p,defaultdict(bool))
        self.assertEqual(p.y,142)

    def test_full_story_and_no_repeat_rewards(self):
        w,p=main.World(),main.Player()
        def interact():
            w.update(p)
            target=w.target()
            if target in w.items: p.x,p.y=w.items[target][:2]
            else:
                npc=next(n for n in w.npcs if n.name==target)
                p.x,p.y=npc.x,npc.y
            w.interact(p)
        for expected in range(1,6):
            interact()
            self.assertEqual(w.quest,expected)
        npc=next(n for n in w.npcs if n.name=='Aarav')
        p.x,p.y=npc.x,npc.y
        w.spar(p)
        for _ in range(3):
            w.duel_cooldown=0
            w.spar(p)
        self.assertEqual(w.quest,6)
        for expected in range(7,10):
            interact()
            self.assertEqual(w.quest,expected)
        score=w.score
        w.interact(p)
        self.assertEqual(w.score,score)

    def test_render_all_stages_and_sizes(self):
        renderer=Renderer()
        w,p=main.World(),main.Player()
        for stage in range(10):
            w.quest=stage
            w.update(p)
            renderer.draw(w,p,pygame.Surface((1280,900)))
        renderer.draw(w,p,pygame.Surface((800,600)),True)

    def test_priority_and_reading_timer(self):
        w,p=main.World(),main.Player()
        w.quest=1
        n=next(n for n in w.npcs if n.name=='Meera')
        n.x,n.y=310,201
        p.x,p.y=310,201
        self.assertEqual(w.nearby(p)[1],'item')
        ticks=w.mission_ticks
        w.update(p)
        self.assertEqual(w.mission_ticks,ticks)

    def test_extra_areas_and_resident_routines(self):
        w,p=main.World(),main.Player()
        p.x,p.y=87,142
        w.door(p)
        self.assertEqual(w.area,'back')
        self.assertEqual((p.x,p.y),(55,201))
        resident=w.residents['back'][1]
        old_x=resident.x
        for _ in range(20): w.update(p)
        self.assertNotEqual(resident.x,old_x)
        p.x,p.y=resident.x,resident.y
        w.interact(p)
        self.assertEqual(w.message[0],'NEEL')
        p.x=45
        w.door(p)
        self.assertEqual(w.area,'building')
        p.x,p.y=410,83
        w.door(p)
        self.assertEqual(w.area,'third')
        self.assertEqual(len(w.residents['third']),4)
        self.assertEqual(sum(len(w.residents[k]) for k in ('third','third_left','third_right')),8)
        Renderer().draw(w,p,pygame.Surface((800,600)))
        p.x=45
        w.door(p)
        self.assertEqual((w.area,p.y),('building',83))

    def test_third_floor_mystery_chapter(self):
        w,p=main.World(),main.Player()
        w.quest=9
        p.x,p.y=410,83
        w.door(p)
        self.assertEqual(w.area,'third')
        for name,expected in (('Mira',10),('Rohan',11)):
            w.update(p)
            resident=next(n for n in w.residents['third'] if n.name==name)
            p.x,p.y=resident.x,resident.y
            w.interact(p)
            self.assertEqual(w.quest,expected)
        p.x,p.y=350,201
        w.door(p)
        self.assertEqual(w.area,'third_right')
        p.x,p.y=408,201
        w.interact(p)
        self.assertEqual(w.quest,12)
        self.assertTrue(w.clue_found)
        p.x=45
        w.door(p)
        p.x=45
        w.door(p)
        self.assertEqual(w.area,'building')
        for name,expected in (('Meera',13),('Aarav',14)):
            w.update(p)
            npc=next(n for n in w.npcs if n.name==name)
            p.x,p.y=npc.x,npc.y
            w.interact(p)
            self.assertEqual(w.quest,expected)

    def test_festival_clues_in_any_order_and_puzzle(self):
        w,p=main.World(),main.Player()
        self.assertEqual(len(w.npcs)+sum(len(group) for group in w.residents.values()),22)
        w.quest=14
        priya=next(n for n in w.npcs if n.name=='Priya')
        p.x,p.y=priya.x,priya.y
        w.interact(p)
        self.assertEqual(w.quest,15)
        for area,name in (('third_left','Leena'),('building','Imran'),('back','Tara')):
            w.area=area
            w.update(p)
            npc=next(n for n in (w.npcs if area=='building' else w.residents[area]) if n.name==name)
            p.x,p.y=npc.x,npc.y
            w.interact(p)
        self.assertEqual(w.quest,16)
        self.assertEqual(len(w.signatures),3)
        w.area='back'
        p.x,p.y=224,201
        w.interact(p)
        self.assertTrue(w.board_open)
        w.choose_lantern(1)
        self.assertEqual(w.quest,16)
        w.interact(p)
        w.choose_lantern(2)
        self.assertEqual(w.quest,17)
        w.area='building'
        w.update(p)
        p.x,p.y=priya.x,priya.y
        w.interact(p)
        self.assertEqual(w.quest,18)
        Renderer().draw(w,p,pygame.Surface((1280,900)))

    def test_lantern_relay_and_finale(self):
        w,p=main.World(),main.Player()
        w.quest=18
        aarav=next(n for n in w.npcs if n.name=='Aarav')
        p.x,p.y=aarav.x,aarav.y
        w.interact(p)
        self.assertEqual(w.quest,19)
        for area in ('third_left','building','back'):
            w.area=area
            p.x,p.y=w.lanterns[area]
            self.assertEqual(w.nearby(p)[2],'festival_lantern')
            w.interact(p)
        self.assertEqual(w.quest,20)
        w.area='building'
        w.update(p)
        priya=next(n for n in w.npcs if n.name=='Priya')
        p.x,p.y=priya.x,priya.y
        w.interact(p)
        self.assertEqual(w.quest,21)
        w.area='third'
        p.x,p.y=238,201
        w.interact(p)
        self.assertEqual(w.quest,22)
        score=w.score
        w.interact(p)
        self.assertEqual(w.score,score)
        Renderer().draw(w,p,pygame.Surface((800,600)))


if __name__=='__main__': unittest.main()
