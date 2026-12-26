"""Exercise the voltage decision rules without running the switching solver."""
import csv
from pathlib import Path
import unittest

from v4_rail_window import audit, bounds, cases, check, dividers


ROOT = Path(__file__).resolve().parents[1] / "KiCAD/v4/verification"


class RailWindow(unittest.TestCase):
    def test_divider_screen(self):
        pairs = list(dividers())
        self.assertEqual(len(pairs), 10)
        self.assertEqual(sum(p[4] for p in pairs), 5)
        self.assertFalse(any(p[5] for p in pairs))
        self.assertGreater(4.90 / .580, 5.10 / .610)
        self.assertEqual(len(list(cases("caps"))), 20)

    def test_cable_loss(self):
        with (ROOT / "rail-corners.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for with_cable, count in [(False, 6), (True, 9)]:
            ranges = [bounds(r if with_cable else dict(r, wire=False)) for r in rows]
            self.assertEqual(sum(a < 4.8 or b > 5.2 for a, b in ranges), count)

    def test_mean_and_transient_are_independent(self):
        row = dict(status="complete", wire=True, min_running_V=4.8, peak_V=5.2,
                   J1_min_V=4.8, J1_max_V=5.2, remote_min_V=4.8, remote_max_V=5.2,
                   TP4_mean_V=5.1, J1_mean_V=5, remote_mean_V=4.9)
        self.assertEqual(check(row), ("pass", "pass"))
        self.assertEqual(check(dict(row, remote_min_V=4.79)), ("fail", "pass"))
        self.assertEqual(check(dict(row, remote_mean_V=4.89)), ("pass", "fail"))
        self.assertEqual(check(dict(row, min_running_V=0)), ("fail", "pass"))
        self.assertEqual(check(dict(row, status="solver_failed")), ("incomplete", "incomplete"))
        for missing in ("", "nan", "inf"):
            with self.assertRaises(ValueError):
                check(dict(row, remote_max_V=missing))

    def test_archived_measurements(self):
        audit(ROOT / "rail-window.csv")


if __name__ == "__main__":
    unittest.main()
