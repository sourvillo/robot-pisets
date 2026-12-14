import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from robot_pisets import A4, gcode, layout, svg


class RenderTest(unittest.TestCase):
    def test_clear_separate_strokes(self):
        strokes = layout("Привет, мир!")
        self.assertGreater(len(strokes), 10)
        self.assertTrue(all(0 < x < A4[0] and 0 < y < A4[1]
                            for line in strokes for x, y in line))
        node = ElementTree.fromstring(svg(strokes))
        self.assertEqual(len(strokes), len(node.findall(".//{*}polyline")))
        trace = gcode(strokes)
        self.assertEqual(trace.count("\nG0 "), len(strokes))
        self.assertNotIn(" Z", trace)
        self.assertNotIn("M3", trace)

    def test_bounds_and_characters(self):
        self.assertEqual(layout(""), [])
        for bad in ("😀", "А" * 1000, "а\n" * 40):
            with self.assertRaises(ValueError):
                layout(bad)

    def test_public_example(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("out.svg", "out.gcode"):
                out = Path(tmp) / name
                subprocess.run([sys.executable, str(root / "robot_pisets.py"),
                                str(root / "examples/hello.txt"), str(out)], check=True)
                if name.endswith(".svg"):
                    self.assertEqual(out.read_bytes(), (root / "examples/hello.svg").read_bytes())
                else:
                    self.assertIn("SIMULATION ONLY", out.read_text())


if __name__ == "__main__":
    unittest.main()
