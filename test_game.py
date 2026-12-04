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


if __name__=='__main__': unittest.main()

