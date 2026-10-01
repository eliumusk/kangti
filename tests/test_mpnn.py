"""Input boundary tests, separate from real model execution evidence."""
import unittest

from kangti.tools.design.mpnn import design_positions


class SequenceDesignTests(unittest.TestCase):
    def test_position_selection_is_explicit_and_cannot_escape_binder(self):
        self.assertEqual(design_positions("2-4,7,3", 8), [2, 3, 4, 7])
        self.assertEqual(design_positions("all", 3), [1, 2, 3])
        for value in ("0", "-1", "9", "4-2", "2-4-5", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                design_positions(value, 8)
