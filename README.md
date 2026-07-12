# PDFMathTranslate-ios

iOS-oriented **`pdf2zh`** fork used by TranslateBlue (canonical Python source for on-device PDF translation).

- **Canonical repo:** https://github.com/msandroid/PDFMathTranslate-ios
- **Desktop/reference fork:** https://github.com/msandroid/PDFMathTranslate-main
- **Upstream (read-only reference):** https://github.com/Byaidu/PDFMathTranslate

TranslateBlue copies `pdf2zh/` from this tree into the app bundle as `PDFMathTranslate-main/` and syncs the same tree into embedded Python `site-packages` at build time.

**Architecture docs (TranslateBlue repo):**

- Fork module analysis: [Architecture/ios-pdf-translation/PDFMATHTRANSLATE_IOS.md](../Architecture/ios-pdf-translation/PDFMATHTRANSLATE_IOS.md)
- End-to-end flow (with Swift): [Architecture/ios-pdf-translation/PDFMATHTRANSLATE_LOGIC.md](../Architecture/ios-pdf-translation/PDFMATHTRANSLATE_LOGIC.md)

## Refresh embedded Python (XCFramework site-packages)

After pulling this fork:

```bash
cd /path/to/TranslateBlue
git -C PDFMathTranslate-ios pull origin main   # or your tracking branch
bash Scripts/copy_pdf2zh_and_generate_pyc.sh   # stages into XCFramework site-packages when present
```

Then rebuild the iOS app (Xcode or `bash Scripts/run_ios_device_xcodebuild_build.sh`). A full rebuild is the preferred refresh when `BUILT_PRODUCTS_DIR` is available.

## Precise mode (pdf2zh_next / v2)

Precise PDF translation needs **`pdf2zh_next`** importable in embedded Python **and** a complete **`babeldoc`** tree (`babeldoc/format/pdf/…`) built for **iOS** (not macOS pip wheels).

### One-time: init upstream source

```bash
cd /path/to/TranslateBlue/PDFMathTranslate
git submodule update --init pdf2zh/kernel/PDFMathTranslate-next.git
```

Upstream: https://github.com/PDFMathTranslate/PDFMathTranslate-next

### Install into XCFramework site-packages (before Xcode build)

```bash
cd /path/to/TranslateBlue
bash PDFMathTranslate-ios/scripts/install_pdf2zh_next_ios_site_packages.sh
```

This copies `pdf2zh_next/` and pure-Python deps into every `Frameworks/Python.xcframework/**/site-packages` tree. It does **not** replace iOS-native `babeldoc` / `pymupdf` binaries by default.

Verify on the host (uses your XCFramework site-packages if `PYTHONPATH` is set, or install path from the script output):

```bash
SITE="Frameworks/Python.xcframework/ios-arm64/lib/python3.12/site-packages"
PYTHONPATH="$SITE" PDF2ZH_EMBEDDED=1 python3.12 PDFMathTranslate-ios/scripts/check_pdf2zh_next_ios.py
```

### Xcode build (automatic)

The **Copy PDFMathTranslate (pdf2zh)** phase:

1. Copies `PDFMathTranslate-next` into `PDFMathTranslate-main/PDFMathTranslate-next` when the submodule exists.
2. Syncs `pdf2zh` and `pdf2zh_next` into the built app’s `site-packages` (`Scripts/ios-python/sync_pdf2zh_*`).

Swift sets `PDF2ZH_EMBEDDED=1` and `PDF2ZH_NEXT_ROOT` to the bundled next tree when present.

The app picks Precise automatically when `precise_is_available()` is true after pdf2zh import; otherwise it uses the fast `translate_stream` path (no user setting).

## Clone (if missing)

```bash
git clone https://github.com/msandroid/PDFMathTranslate-ios.git PDFMathTranslate-ios
git clone https://github.com/msandroid/PDFMathTranslate-main.git PDFMathTranslate-main
```
