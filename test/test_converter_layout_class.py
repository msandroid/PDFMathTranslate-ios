"""layout_class_at Y-flip contract (numpy only)."""

import unittest

import numpy as np


def layout_class_at(layout: np.ndarray, x: float, y: float) -> int:
    h, w = layout.shape
    cx = int(np.clip(x, 0, w - 1))
    cy = int(np.clip(h - 1 - y, 0, h - 1))
    return int(layout[cy, cx])


class TestLayoutClassAt(unittest.TestCase):
    def test_top_of_page_maps_to_row_zero(self) -> None:
        layout = np.zeros((100, 50), dtype=int)
        layout[0, 25] = 5
        layout[99, 25] = 3
        self.assertEqual(layout_class_at(layout, 25, 99), 5)
        self.assertEqual(layout_class_at(layout, 25, 0), 3)

    def test_figure_reserved_zero(self) -> None:
        layout = np.full((10, 10), 2, dtype=int)
        layout[2:5, 2:5] = 0
        cls = layout_class_at(layout, 3, 7)
        self.assertEqual(cls, 0)


if __name__ == "__main__":
    unittest.main()
