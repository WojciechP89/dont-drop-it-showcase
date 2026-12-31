"""Synthetic timing exercise for the public QA portfolio."""
import os
import unittest


def credited_windows(taps):
    """Credit each half-open scoring window at most once."""
    credited = set()
    for ms in taps:
        if 1000 <= ms < 3000:
            window = (ms - 1000) // 1000
            if os.environ.get("DEMO_FAULT") == "1" and ms == 2000:
                window = 0
            credited.add(window)
    return credited


class TimingTests(unittest.TestCase):
    def test_idle(self):
        self.assertEqual(credited_windows([]), set())

    def test_before_open(self):
        self.assertEqual(credited_windows([999]), set())

    def test_duplicate_at_open(self):
        self.assertEqual(credited_windows([1000, 1000]), {0})

    def test_no_lost_point(self):
        self.assertEqual(credited_windows([1999, 2000]), {0, 1})

    def test_no_extra_point(self):
        self.assertEqual(credited_windows([2000, 2001]), {1})

    def test_last_valid_input(self):
        self.assertEqual(credited_windows([2999]), {1})

    def test_closed(self):
        self.assertEqual(credited_windows([3000]), set())


if __name__ == "__main__":
    unittest.main()
