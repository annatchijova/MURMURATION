import unittest

from murmuration.model import Bird, Flock


class FlockTests(unittest.TestCase):
    def test_seeded_is_reproducible(self):
        a = Flock.seeded(width=30, height=12, count=10, seed=42)
        b = Flock.seeded(width=30, height=12, count=10, seed=42)
        self.assertEqual(a.birds, b.birds)
        for _ in range(20):
            self.assertEqual(a.step(), b.step())

    def test_different_seeds_differ(self):
        a = Flock.seeded(width=30, height=12, count=10, seed=1)
        b = Flock.seeded(width=30, height=12, count=10, seed=2)
        self.assertNotEqual(a.birds, b.birds)

    def test_toroidal_wrap(self):
        flock = Flock(10, 10, [Bird(9, 5, 1, 0)])
        flock.step()
        self.assertEqual(flock.birds[0], Bird(0, 5, 1, 0))

    def test_separation_moves_apart(self):
        flock = Flock(20, 20, [
            Bird(10, 10, 1, 0),
            Bird(11, 10, -1, 0),
        ])
        flock.step()
        left, right = flock.birds
        self.assertEqual((left.vx, left.vy), (-1, 0))
        self.assertEqual((right.vx, right.vy), (1, 0))

    def test_run_includes_initial_frame(self):
        flock = Flock.seeded(width=20, height=10, count=5, seed=3)
        frames = list(flock.run(3))
        self.assertEqual([f.step for f in frames], [0, 1, 2, 3])

    def test_invalid_velocity_rejected(self):
        with self.assertRaises(ValueError):
            Flock(10, 10, [Bird(1, 1, 2, 0)])


if __name__ == "__main__":
    unittest.main()
