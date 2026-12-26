import tempfile
import unittest
from pathlib import Path
from compare import compare, read
from demo import generate


class SwitchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.csv"
        generate(self.path, 6)
        self.a = read(self.path)
        generate(self.path, 2)
        self.b = read(self.path)

    def test_known_offsets(self):
        self.assertEqual(compare(self.a, self.b), dict(
            shared=2, evaluated=1, excluded=1, baseline_p95_px=6, candidate_p95_px=2))

    def test_one_missing_neighbor_excludes_both(self):
        self.b[1] = (self.b[1][0], False, None)
        result = compare(self.a, self.b)
        self.assertEqual(result["evaluated"], 0)
        self.assertIsNone(result["baseline_p95_px"])

    def test_unshared_switch(self):
        self.b[2] = (self.b[2][0], False, self.b[2][2])
        self.assertEqual(compare(self.a, self.b)["shared"], 1)

    def test_edges(self):
        for i in (0, -1):
            self.a[i] = (self.a[i][0], True, self.a[i][2])
        self.assertEqual(compare(self.a, self.a)["excluded"], 3)

    def test_alignment(self):
        with self.assertRaises(ValueError):
            compare(self.a, self.b[:-1])
        self.b[0] = (-1, False, self.b[0][2])
        with self.assertRaises(ValueError):
            compare(self.a, self.b)

    def test_invalid_input(self):
        original = self.path.read_text()
        for old, new in [("0.04,", "0.0,"), ("0.04,", "nan,"),
                         ("L0_u", "missing"), ("80,120,", "inf,120,")]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.path.write_text(original.replace(old, new, 1))
                read(self.path)
