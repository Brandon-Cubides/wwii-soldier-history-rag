"""
Batch-convert scanned JPEGs into .txt files ready for sources/.

Setup:
    pip install pytesseract pillow
    (Mac) brew install tesseract       -- the actual OCR engine, required
    (Windows) install from: https://github.com/UB-Mannheim/tesseract/wiki

Usage:
    Put your .jpg/.jpeg scans in a folder called "scans/"
    Run: python3 ocr.py
    Extracted text will be saved as .txt files directly in sources/
"""

import os
import glob
from PIL import Image
import pytesseract

SCANS_DIR = "scans"
OUTPUT_DIR = "sources"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    image_files = glob.glob(os.path.join(SCANS_DIR, "*.jpg")) + \
                  glob.glob(os.path.join(SCANS_DIR, "*.jpeg"))

    if not image_files:
        print(f"No .jpg/.jpeg files found in {SCANS_DIR}/ -- add some scans first.")
        return

    for filepath in image_files:
        filename = os.path.splitext(os.path.basename(filepath))[0]
        print(f"Processing {filename}...")

        image = Image.open(filepath)
        text = pytesseract.image_to_string(image)

        out_path = os.path.join(OUTPUT_DIR, f"{filename}.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"  -> saved {out_path} ({len(text)} characters)")

    print("\nDone. Review the .txt files for OCR errors before running ingest.py --")
    print("scanned text often has small mistakes worth spot-checking.")


if __name__ == "__main__":
    main()
