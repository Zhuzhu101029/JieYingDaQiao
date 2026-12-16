import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'Content' / 'Python'))
from jy_gait import Gait, WALK, RUN, OPPOSITE


class MovementTests(unittest.TestCase):
    def run_key(self, key='W'):
        g = Gait()
        self.assertEqual(g.update(key, 0, 0), WALK)
        g.update('', .07, 0)
        g.update(key, .18, 0)
        self.assertEqual(g.update(key, .4, 0), RUN)
        return g

    def test_held_repeat_is_walk(self):
        for key in 'WASD':
            g = Gait()
            for i in range(250):
                self.assertEqual(g.update(key, i / 60, 0, key), 160)

    def test_double_and_release(self):
        for key in 'WASD':
            g = self.run_key(key)
            self.assertEqual(g.update('', .42, 0), WALK)
            self.assertEqual(g.update(key, .47, 0), WALK)

    def test_within_frame_tap(self):
        g = Gait()
        g.update('', 0, 0, 'W')
        g.update('W', .18, 0)
        self.assertEqual(g.update('W', .39, 0), 270)

    def test_timeout(self):
        g = Gait()
        g.update('W', 0, 0)
        g.update('', .07, 0)
        self.assertEqual(g.update('W', .29, 0), WALK)

    def test_switch_and_diagonal(self):
        g = Gait()
        for i, keys in enumerate(('W', 'A', 'W', '', 'WD', 'D', '')):
            self.assertEqual(g.update(keys, .05*i, 0), WALK)
        g = self.run_key()
        self.assertEqual(g.update('WD', .44, 0), RUN)
        self.assertEqual(g.update('D', .48, 0), WALK)

    def test_opposite(self):
        for k, opposite in OPPOSITE.items():
            g = self.run_key(k)
            self.assertEqual(g.update(k+opposite, .46, 0), WALK)
            self.assertEqual(g.update(k, .5, 0), WALK)

    def test_fast_yaw_and_recovery(self):
        g = self.run_key()
        self.assertEqual(g.update('W', .48, 20), WALK)
        self.assertLess(g.update('W', .56, 20), RUN)
        self.assertEqual(g.update('W', .78, 20), RUN)

    def test_yaw_seam(self):
        g = self.run_key()
        g.yaw = 179
        self.assertEqual(g.update('W', .45, -179), RUN)

    def test_pause_or_replay(self):
        g = self.run_key()
        self.assertEqual(g.update('W', 1.5, 0), WALK)
        g = self.run_key()
        g.reset()
        self.assertEqual(g.update('W', .44, 0), WALK)

    def test_fps(self):
        for fps in (15, 30, 60, 120, 240):
            g = Gait()
            for frame in range(fps):
                keys = 'W' if frame == 0 or frame >= round(.2*fps) else ''
                speed = g.update(keys, frame / fps, -90)
            self.assertEqual(speed, RUN)


if __name__ == '__main__':
    unittest.main(verbosity=2)
