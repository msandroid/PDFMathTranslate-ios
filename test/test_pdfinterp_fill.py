"""pdfinterp fill preservation (zero-dependency unittest via importlib).

  python3 -m unittest PDFMathTranslate-ios.test.test_pdfinterp_fill
"""

import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

_spec = importlib.util.spec_from_file_location(
    "pdf2zh_pdfinterp",
    _ROOT / "pdf2zh" / "pdfinterp.py",
)
assert _spec is not None and _spec.loader is not None
_pdfinterp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pdfinterp)

PDFPageInterpreterEx = _pdfinterp.PDFPageInterpreterEx


class _StubInterpreter(PDFPageInterpreterEx):
    def __init__(self) -> None:
        self.rsrcmgr = MagicMock()
        self.device = MagicMock()
        self.obj_patch = {}
        self.graphicstate = SimpleNamespace(ncolor=None)
        self.curpath = [("re", 0, 0, 10, 10)]
        self.ctm = (1, 0, 0, 1, 0, 0)
        self._layout_page_id = 0
        self.device.layout = {0: __import__("numpy").zeros((100, 100), dtype=int)}


class TestPdfinterpFill(unittest.TestCase):
    def test_black_fill_not_preserved(self) -> None:
        interp = _StubInterpreter()
        interp.graphicstate.ncolor = (0, 0, 0)
        self.assertFalse(interp._should_preserve_fill())

    def test_colored_fill_preserved_in_figure_mask(self) -> None:
        interp = _StubInterpreter()
        interp.device.layout = {0: __import__("numpy").zeros((100, 100), dtype=int)}
        interp._point_in_reserved_layout = lambda x, y: True  # type: ignore[method-assign]
        interp.graphicstate.ncolor = (0.2, 0.8, 0.1)
        self.assertTrue(interp._should_preserve_fill())

    def test_is_black_cmyk(self) -> None:
        self.assertTrue(PDFPageInterpreterEx._is_black_color((0, 0, 0, 1)))

    def test_form_keep_original_one_corner_hit(self) -> None:
        interp = _StubInterpreter()
        hits = [0]

        def fake_pixel(px: float, py: float):
            hits[0] += 1
            return 0 if hits[0] == 1 else 2

        interp._layout_pixel = fake_pixel  # type: ignore[method-assign]
        self.assertTrue(
            interp._form_should_keep_original_stream((0, 0, 10, 10), (1, 0, 0, 1, 0, 0))
        )


if __name__ == "__main__":
    unittest.main()
