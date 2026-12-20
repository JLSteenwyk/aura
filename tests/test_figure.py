"""Recover job values from exported SVG marks, independently from the plotter."""

import csv
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

STUDY = Path(__file__).resolve().parents[1] / "examples/foldline/studies"


class Press(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (STUDY / "proofs.csv").open(encoding="utf-8") as f:
            cls.rows = list(csv.DictReader(f))

    def test_read_marks(self):
        for filename in ["figure.svg", "figure-narrow.svg"]:
            with self.subTest(filename=filename):
                tree = ElementTree.parse(STUDY / filename)
                groups = {n.get("id"): n for n in tree.iter() if n.get("id")}
                tags = {el.text: el for el in tree.findall(".//{*}text")}
                low, high = (float(tags[k].get("x")) for k in ("0.0", "1.0"))
                self.assertLess(low, high)
                for pos in range(6):
                    value = pos * 0.2
                    self.assertAlmostEqual(
                        float(tags[f"{value:.1f}"].get("x")),
                        low + (high - low) * value,
                        4,
                    )
                count = 0
                for row in self.rows:
                    job = row["job"]
                    for role, color, shape in [
                        ("first", "#2350a0", "C"),
                        ("second", "#a74618", "L"),
                    ]:
                        gid = f"job-{job}-{role}"
                        if not row[role + "_mm"]:
                            self.assertNotIn(gid, groups)
                            self.assertNotIn("pair-" + job, groups)
                            continue
                        mark = groups[gid].find(".//{*}use")
                        x, y = float(mark.get("x")), float(mark.get("y"))
                        self.assertAlmostEqual(
                            (x - low) / (high - low), float(row[role + "_mm"]), 6
                        )
                        # Mark must be on the row facing this printed ID.
                        nearest = min(
                            self.rows,
                            key=lambda r: abs(float(tags[r["job"]].get("y")) - y),
                        )
                        self.assertEqual(nearest["job"], job)
                        self.assertIn(color, mark.get("style"))
                        ref = mark.get("{http://www.w3.org/1999/xlink}href")[1:]
                        self.assertIn(shape, groups[ref].get("d"))
                        count += 1
                self.assertEqual(
                    len([k for k in groups if k.startswith("job-")]), count
                )
                self.assertEqual(11, count)
                self.assertEqual(5, len([k for k in groups if k.startswith("pair-")]))
                self.assertIn("Offset between ink layers (mm)", tags)
                self.assertIn("No second", tags)

    def test_page_and_caption(self):
        page = (STUDY / "press.html").read_text(encoding="utf-8")
        self.assertIn("Simulated data", page)
        rows = re.findall(
            r'<tr><th scope="row">(\d+)</th><td>(.*?)</td><td>(.*?)</td></tr>', page
        )
        self.assertEqual(
            [(r["job"], r["first_mm"], r["second_mm"] or "Missing") for r in self.rows],
            rows,
        )
        pairs = [r for r in self.rows if r["first_mm"] and r["second_mm"]]
        lower = [r for r in pairs if float(r["first_mm"]) > float(r["second_mm"])]
        self.assertEqual([r["job"] for r in lower], ["014", "016", "017", "019"])
        for message in [
            f"in {len(lower)} of {len(pairs)} complete pairs",
            "015 it rose from 0.31 to 0.46 mm",
            "018 has no second reading",
        ]:
            self.assertEqual(page.count(message), 2)
            for svg in ("figure.svg", "figure-narrow.svg"):
                self.assertIn(message, (STUDY / svg).read_text())


if __name__ == "__main__":
    unittest.main()
