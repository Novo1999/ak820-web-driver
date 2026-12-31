import importlib.machinery
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("ak820", str(HERE / "ak820"))
ak = importlib.util.module_from_spec(importlib.util.spec_from_loader("ak820", loader))
loader.exec_module(ak)


class Lighting(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        ak.CONFIG = Path(self.dir.name) / "ak820.json"
        self.sent = []
        ak.send = lambda look: self.sent.append(ak.get_report(look))

    def sync(self, locked=False, now="12:00"):
        with ak.open_state() as state:
            ak.sync(state, locked, now)
            return state

    def set(self, **patch):
        with ak.open_state() as state:
            ak.change(state, patch)

    def test_effects_match_the_web_page(self):
        table = re.findall(r"\[(\d+), '([^']+)'\]", (HERE / "protocol.js").read_text())
        self.assertEqual({n.lower().replace(" ", "-"): int(m) for m, n in table}, ak.EFFECTS)

    def test_nothing_is_sent_before_a_look_is_set(self):
        self.sync()
        self.sync(locked=True, now="23:00")
        self.assertEqual(self.sent, [])

    def test_lock_and_unlock(self):
        self.set(mode=12, brightness=3)
        for locked in (False, True, True, False, False):
            self.sync(locked)
        self.assertEqual([r[4] for r in self.sent], [3, 0, 3])

    def test_night_dims_once_and_morning_restores(self):
        self.set(brightness=4)
        for now in ("21:59", "22:00", "23:30", "06:59", "07:00"):
            self.sync(now=now)
        self.assertEqual([r[4] for r in self.sent], [4, 1, 4])

    def test_night_brightness_change_lasts_until_morning(self):
        self.set(brightness=4)
        self.sync(now="23:00")
        self.set(brightness=3)
        self.set(mode=16)
        self.assertEqual(self.sync(now="23:01")["showing"]["brightness"], 3)
        morning = self.sync(now="08:00")["showing"]
        self.assertEqual((morning["brightness"], morning["mode"]), (4, 16))

    def test_morning_while_locked_stays_dark_until_unlock(self):
        self.set(brightness=4)
        self.sync(now="23:00")
        self.sync(locked=True, now="23:01")
        self.sync(locked=True, now="08:00")
        self.assertTrue(all(r[4] == 0 for r in self.sent[1:]))
        self.sync(now="08:01")
        self.assertEqual(self.sent[-1][4], 4)

    def test_failed_send_is_retried(self):
        self.set(brightness=2)
        working = ak.send

        def broken(_look):
            raise ak.KeyboardError("unplugged")
        ak.send = broken
        with self.assertRaises(ak.KeyboardError):
            self.sync()
        ak.send = working
        self.sync()
        self.assertEqual(len(self.sent), 1)

    def test_same_day_window(self):
        night = {"enabled": True, "start": "01:00", "end": "05:00"}
        self.assertEqual([ak.get_period(night, t) for t in ("00:59", "01:00", "05:00")], ["day", "night", "day"])

    def test_bad_looks_are_refused(self):
        for bad in ({"mode": 2}, {"brightness": 5}, {"speed": 0}, {"power": 1}):
            with self.assertRaises(ValueError):
                ak.get_report({**ak.FACTORY, **bad})


if __name__ == "__main__":
    unittest.main()
