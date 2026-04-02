"""
Generate three sample historical deed images for testing HistDoc Parser.

Run:  python generate_samples.py
Output: deed_clean.png, deed_noisy.png, deed_typed.png
"""

import random
import textwrap
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    raise SystemExit("Install Pillow first:  pip install Pillow")


# ---------------------------------------------------------------------------
# Deed text templates
# ---------------------------------------------------------------------------

DEED_HANDWRITTEN = textwrap.dedent("""\
    THIS INDENTURE made this fifteenth day of March in the year
    of our Lord one thousand eight hundred and forty-two,
    BETWEEN JOHN WILLIAM HARTLEY of the County of Lancaster,
    State of Pennsylvania, of the first part, AND SAMUEL EZRA
    BOWEN of the same County and State, of the second part.

    WITNESSETH, That the said party of the first part, for and
    in consideration of the sum of Four Hundred Dollars lawful
    money of the United States, doth grant, bargain, sell and
    confirm unto the said party of the second part a certain
    tract of land situate in Lancaster County, Pennsylvania,
    containing TWO HUNDRED AND FORTY ACRES more or less,
    bounded on the north by the lands of Thomas Greenfield,
    on the east by Mill Creek, on the south by the King's
    Highway, and on the west by the lands of Robert Ashby.

    Deed Number 4471. Recorded in Book Vol. XII, Page 88.

    IN WITNESS WHEREOF the said parties have hereunto set their
    hands and seals the day and year first above written.

    Signed: John William Hartley
    Witness: Mary Ann Whitmore
""")

DEED_TYPED = textwrap.dedent("""\
    COMMONWEALTH OF VIRGINIA
    DEED OF CONVEYANCE

    Know All Men By These Presents that on this 3rd day of
    July, 1887, ELIZA MARGARET FOSTER, widow, of Albemarle
    County, Virginia, hereinafter "Grantor," for and in
    consideration of the sum of SIX HUNDRED FIFTY DOLLARS
    ($650.00), does hereby grant and convey unto HENRY
    AUGUSTUS COLE, of the same county, hereinafter "Grantee,"
    all that certain parcel of land containing EIGHTY ACRES,
    more or less, situate in Albemarle County, Virginia,
    bounded on the north by the South Fork of the Rivanna
    River, on the east by the property of James Randolph,
    on the south by Old Mountain Road, and on the west by
    Cedar Run.

    Deed No. 2203. Liber 9, Folio 144.

    This conveyance is made subject to all easements and
    rights-of-way of record.

    ELIZA MARGARET FOSTER (SEAL)
    Acknowledged before me this 3rd day of July, 1887.
    Notary Public: William S. Hughes
""")

DEED_GRANT = textwrap.dedent("""\
    LAND GRANT — STATE OF GEORGIA
    Issued the twenty-second day of September, 1801

    By His Excellency JOSIAH TATTNALL, Governor of the
    State of Georgia:

    To all to whom these Presents shall come — Greeting:

    KNOW YE, That there is granted by the said State unto
    CORNELIUS AUGUST FITZWILLIAM one hundred and sixty acres
    of land in the County of Burke, State of Georgia, survey
    number 312, bounded on the north by vacant land, on the
    east by the Great Ogeechee River, on the south by the
    lands of Patrick O'Brien, and on the west by Pine
    Barren Road.

    Deed Number 847. Volume 3, Page 19.

    IN TESTIMONY WHEREOF, I have hereunto set my hand and
    caused the Great Seal of the State to be affixed.

    Josiah Tattnall, Governor
    Recorded: October 4, 1801
""")


# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------

BG_COLOR = (245, 235, 210)      # aged parchment
TEXT_COLOR = (40, 25, 10)       # dark ink
MARGIN = 60
LINE_SPACING = 6
FONT_SIZE_HAND = 22
FONT_SIZE_TYPE = 20


def _make_canvas(width: int = 900, height: int = 1100) -> tuple:
    img = Image.new("RGB", (width, height), color=BG_COLOR)
    draw = ImageDraw.Draw(img)
    return img, draw


def _load_font(size: int, mono: bool = False):
    """Try to load a system font; fall back to default."""
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "/System/Library/Fonts/Courier.ttc"]
        if mono else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
         "/System/Library/Fonts/Times.ttc",
         "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                from PIL import ImageFont
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    from PIL import ImageFont
    return ImageFont.load_default()


def _draw_text(draw: ImageDraw.Draw, text: str, font, width: int):
    """Word-wrap and draw text, returning final y position."""
    x, y = MARGIN, MARGIN
    max_w = width - 2 * MARGIN

    for line in text.splitlines():
        if not line.strip():
            y += font.size + LINE_SPACING
            continue
        # Wrap long lines
        wrapped = textwrap.wrap(line, width=70) or [""]
        for wline in wrapped:
            draw.text((x, y), wline, font=font, fill=TEXT_COLOR)
            y += font.size + LINE_SPACING
    return y


def _add_aged_texture(img: Image.Image, strength: float = 0.15) -> Image.Image:
    """Add random noise to simulate document aging."""
    import random
    px = img.load()
    w, h = img.size
    for _ in range(int(w * h * strength)):
        x = random.randint(0, w - 1)
        y = random.randint(0, h - 1)
        r, g, b = px[x, y]
        delta = random.randint(-30, 30)
        px[x, y] = (
            max(0, min(255, r + delta)),
            max(0, min(255, g + delta)),
            max(0, min(255, b + delta)),
        )
    return img


def _add_heavy_noise(img: Image.Image) -> Image.Image:
    """Simulate a degraded, low-quality scan."""
    # Add substantial noise
    img = _add_aged_texture(img, strength=0.4)
    # Blur slightly
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    # Add vertical streak artifacts
    draw = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(random.randint(3, 8)):
        x = random.randint(0, w)
        alpha = random.randint(20, 60)
        draw.line([(x, 0), (x + random.randint(-5, 5), h)],
                  fill=(180, 160, 130), width=random.randint(1, 3))
    return img


def _add_border(draw: ImageDraw.Draw, size: tuple):
    w, h = size
    draw.rectangle([20, 20, w - 20, h - 20], outline=(160, 130, 90), width=2)


# ---------------------------------------------------------------------------
# Image generators
# ---------------------------------------------------------------------------

def make_clean_handwritten(out_path: Path):
    img, draw = _make_canvas()
    font = _load_font(FONT_SIZE_HAND)
    _add_border(draw, img.size)
    _draw_text(draw, DEED_HANDWRITTEN, font, img.width)
    img = _add_aged_texture(img, strength=0.05)
    img.save(out_path)
    print(f"  Saved: {out_path}")


def make_noisy_degraded(out_path: Path):
    img, draw = _make_canvas()
    font = _load_font(FONT_SIZE_HAND)
    _add_border(draw, img.size)
    _draw_text(draw, DEED_GRANT, font, img.width)
    img = _add_heavy_noise(img)
    img.save(out_path)
    print(f"  Saved: {out_path}")


def make_typed_document(out_path: Path):
    img, draw = _make_canvas()
    font = _load_font(FONT_SIZE_TYPE, mono=True)
    _add_border(draw, img.size)
    _draw_text(draw, DEED_TYPED, font, img.width)
    img = _add_aged_texture(img, strength=0.02)
    img.save(out_path)
    print(f"  Saved: {out_path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    out_dir = Path(__file__).parent
    print("Generating sample deed images...")
    make_clean_handwritten(out_dir / "deed_clean.png")
    make_typed_document(out_dir / "deed_typed.png")
    make_noisy_degraded(out_dir / "deed_noisy.png")
    print("Done. Upload these files to test HistDoc Parser.")
