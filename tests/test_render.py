import unittest

from murmuration.model import Bird, Frame
from murmuration.render import render


class RenderTests(unittest.TestCase):
    def test_ascii_render(self):
        frame = Frame(5, 5, (Bird(2, 2, 1, 0),), 0)
        out = render(frame, ascii_only=True)
        self.assertIn(">", out)
        self.assertTrue(out.startswith("+-----+"))

    def test_collision_marker(self):
        frame = Frame(5, 5, (
            Bird(2, 2, 1, 0),
            Bird(2, 2, -1, 0),
        ), 0)
        self.assertIn("*", render(frame, ascii_only=True))


if __name__ == "__main__":
    unittest.main()
