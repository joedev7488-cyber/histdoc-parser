import os
import io
from pathlib import Path
from typing import Optional

try:
    import pytesseract
    from PIL import Image
    import pdf2image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "/app/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Tesseract config for historical documents — PSM 6 = uniform block of text
TESS_CONFIG = r"--oem 3 --psm 6"


def run_ocr(file_bytes: bytes, filename: str) -> str:
    """
    Run Tesseract OCR on an uploaded image or PDF.
    Returns the extracted text.
    """
    if not TESSERACT_AVAILABLE:
        return _mock_ocr(filename)

    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        return _ocr_pdf(file_bytes)
    else:
        return _ocr_image(file_bytes)


def _ocr_image(file_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(file_bytes))
    # Convert to RGB if needed (e.g. RGBA PNGs)
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    text = pytesseract.image_to_string(image, config=TESS_CONFIG)
    return text.strip()


def _ocr_pdf(file_bytes: bytes) -> str:
    pages = pdf2image.convert_from_bytes(file_bytes, dpi=300)
    all_text = []
    for page in pages:
        text = pytesseract.image_to_string(page, config=TESS_CONFIG)
        all_text.append(text.strip())
    return "\n\n--- PAGE BREAK ---\n\n".join(all_text)


def _mock_ocr(filename: str) -> str:
    """Fallback when Tesseract is not installed — returns a sample deed text."""
    return (
        "THIS INDENTURE made this fifteenth day of March in the year of our Lord "
        "one thousand eight hundred and forty-two, between JOHN WILLIAM HARTLEY "
        "of the County of Lancaster, State of Pennsylvania, of the first part, "
        "and SAMUEL EZRA BOWEN of the same County and State, of the second part. "
        "WITNESSETH, That the said party of the first part, for and in consideration "
        "of the sum of Four Hundred Dollars lawful money of the United States, "
        "doth grant, bargain, sell and confirm unto the said party of the second part "
        "a certain tract of land situate in Lancaster County, Pennsylvania, containing "
        "TWO HUNDRED AND FORTY ACRES more or less, bounded on the north by the lands "
        "of Thomas Greenfield, on the east by Mill Creek, on the south by the King's "
        "Highway, and on the west by the lands of Robert Ashby. Deed Number 4471. "
        "IN WITNESS WHEREOF the said parties have hereunto set their hands and seals "
        "the day and year first above written. Signed: John William Hartley."
    )


def save_upload(file_bytes: bytes, filename: str) -> str:
    """Persist uploaded file to disk; returns relative path."""
    safe_name = Path(filename).name
    dest = UPLOAD_DIR / safe_name
    # Avoid collisions
    counter = 1
    while dest.exists():
        stem = Path(safe_name).stem
        ext = Path(safe_name).suffix
        dest = UPLOAD_DIR / f"{stem}_{counter}{ext}"
        counter += 1
    dest.write_bytes(file_bytes)
    return str(dest)
