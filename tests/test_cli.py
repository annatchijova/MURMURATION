import io
import json
import unittest
from contextlib import redirect_stdout

from murmuration.cli import main


class CliTests(unittest.TestCase):
    def test_json_mode(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["--json", "--steps", "2", "--birds", "3", "--width", "10", "--height", "10", "--seed", "7"])
        self.assertEqual(rc, 0)
        lines = buf.getvalue().splitlines()
        self.assertEqual(len(lines), 3)
        records = [json.loads(line) for line in lines]
        self.assertEqual([r["step"] for r in records], [0, 1, 2])
        self.assertTrue(all(len(r["birds"]) == 3 for r in records))


if __name__ == "__main__":
    unittest.main()
