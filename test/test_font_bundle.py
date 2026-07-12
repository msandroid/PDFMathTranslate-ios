"""font_bundle helpers (zero-dependency unittest).

  python3 -m unittest PDFMathTranslate-ios.test.test_font_bundle
  # or from PDFMathTranslate-ios:
  python3 -m unittest test.test_font_bundle
"""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "pdf2zh_font_bundle",
    _ROOT / "pdf2zh" / "font_bundle.py",
)
assert _spec is not None and _spec.loader is not None
_font_bundle = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_font_bundle)

BUNDLE_CORE_FONT_NAMES = _font_bundle.BUNDLE_CORE_FONT_NAMES
font_name_for_lang = _font_bundle.font_name_for_lang
resolve_font_in_bundle_dir = _font_bundle.resolve_font_in_bundle_dir
validate_bundle_font_directory = _font_bundle.validate_bundle_font_directory
warm_font_cache_from_bundle = _font_bundle.warm_font_cache_from_bundle


class TestFontBundle(unittest.TestCase):
    def test_font_name_for_lang(self):
        self.assertEqual(font_name_for_lang("ja"), "NotoSerifCJKjp-Regular.otf")
        self.assertEqual(font_name_for_lang("en"), "GoNotoKurrent-Regular.ttf")
        self.assertEqual(font_name_for_lang("ar"), "GoNotoKurrent-Regular.ttf")
        self.assertEqual(font_name_for_lang("ja", bold=True), "NotoSerifCJKjp-Bold.otf")

    def test_validate_bundle_missing(self):
        present, missing = validate_bundle_font_directory(Path("/nonexistent"))
        self.assertEqual(present, [])
        self.assertEqual(missing, list(BUNDLE_CORE_FONT_NAMES))

    def test_warm_cache_from_bundle(self):
        with tempfile.TemporaryDirectory() as bundle, tempfile.TemporaryDirectory() as cache:
            src = Path(bundle) / "GoNotoKurrent-Regular.ttf"
            src.write_bytes(b"x" * 5000)
            os.environ["PDF2ZH_BUNDLE_FONTS_DIR"] = bundle
            os.environ["PDF2ZH_FONT_CACHE_DIR"] = cache
            try:
                n = warm_font_cache_from_bundle()
                self.assertEqual(n, 1)
                dest = Path(cache) / "GoNotoKurrent-Regular.ttf"
                self.assertTrue(dest.is_file())
                self.assertEqual(dest.stat().st_size, 5000)
                n2 = warm_font_cache_from_bundle()
                self.assertEqual(n2, 0)
            finally:
                os.environ.pop("PDF2ZH_BUNDLE_FONTS_DIR", None)
                os.environ.pop("PDF2ZH_FONT_CACHE_DIR", None)

    def test_legacy_alias(self):
        with tempfile.TemporaryDirectory() as bundle:
            legacy = Path(bundle) / "SourceHanSerifJP-Regular.ttf"
            legacy.write_bytes(b"y" * 5000)
            got = resolve_font_in_bundle_dir(Path(bundle), "NotoSerifCJKjp-Regular.otf")
            self.assertEqual(got, legacy)


if __name__ == "__main__":
    unittest.main()
