"""
NLP extraction layer for HistDoc Parser.

Uses spaCy (en_core_web_sm) for named-entity recognition and
regex patterns for domain-specific fields (land measurements,
boundary descriptions, deed numbers).
"""

import re
from typing import List

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except (ImportError, OSError):
    nlp = None
    SPACY_AVAILABLE = False

from .models import ExtractedFields


# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

# Acreage / land measurements
ACREAGE_RE = re.compile(
    r"\b(\d[\d,]*(?:\.\d+)?)\s*(?:and\s+\d+/\d+)?\s*"
    r"(acres?|roods?|perches?|square\s+(?:feet|yards|chains)|chains?)\b",
    re.IGNORECASE,
)

# Boundary descriptions
BOUNDARY_RE = re.compile(
    r"bounded?\s+on\s+the\s+(north(?:east|west)?|south(?:east|west)?|east|west)"
    r"(?:\s+(?:side|end))?\s+by\s+([^,;.]{3,80})",
    re.IGNORECASE,
)

# Deed / instrument numbers
DEED_NUM_RE = re.compile(
    r"(?:deed|instrument|book|volume|liber|folio|page|no\.?|number)\s*[:#]?\s*(\d{1,6})",
    re.IGNORECASE,
)

# Fallback date regex when spaCy is unavailable
DATE_RE = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|"
    r"October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}\b"
    r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    r"|\b(?:the\s+)?(?:first|second|third|(?:\w+teenth)|(?:twenty[\s-]\w+)|"
    r"(?:thirtieth?|thirtieth)|(?:(?:twenty|thirty|forty|fifty)?[-\s]?\w+))\s+"
    r"day\s+of\s+(?:January|February|March|April|May|June|July|August|September|"
    r"October|November|December)",
    re.IGNORECASE,
)

# Fallback person regex (Title + Name)
PERSON_RE = re.compile(
    r"\b(?:Mr\.?|Mrs\.?|Miss|Dr\.?|Rev\.?|Capt\.?|Col\.?|Maj\.?|Gen\.?|Hon\.?)?\s*"
    r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b"
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_fields(text: str) -> ExtractedFields:
    persons: List[str] = []
    dates: List[str] = []
    places: List[str] = []

    if SPACY_AVAILABLE and nlp is not None:
        doc = nlp(text)
        for ent in doc.ents:
            val = ent.text.strip()
            if not val:
                continue
            if ent.label_ == "PERSON" and val not in persons:
                persons.append(val)
            elif ent.label_ == "DATE" and val not in dates:
                dates.append(val)
            elif ent.label_ in ("GPE", "LOC", "FAC") and val not in places:
                places.append(val)
    else:
        # Regex fallbacks
        for m in DATE_RE.finditer(text):
            val = m.group(0).strip()
            if val not in dates:
                dates.append(val)
        for m in PERSON_RE.finditer(text):
            val = m.group(0).strip()
            # Filter out common false-positives
            if len(val.split()) >= 2 and val not in persons:
                persons.append(val)

    acreage = _extract_acreage(text)
    boundaries = _extract_boundaries(text)
    deed_numbers = _extract_deed_numbers(text)

    return ExtractedFields(
        persons=persons,
        dates=dates,
        places=places,
        acreage=acreage,
        boundaries=boundaries,
        deed_numbers=deed_numbers,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _extract_acreage(text: str) -> List[str]:
    results = []
    for m in ACREAGE_RE.finditer(text):
        val = m.group(0).strip()
        if val not in results:
            results.append(val)
    return results


def _extract_boundaries(text: str) -> List[str]:
    results = []
    for m in BOUNDARY_RE.finditer(text):
        direction = m.group(1).strip().lower()
        landmark = m.group(2).strip().rstrip(",;.")
        entry = f"{direction.capitalize()}: {landmark}"
        if entry not in results:
            results.append(entry)
    return results


def _extract_deed_numbers(text: str) -> List[str]:
    results = []
    for m in DEED_NUM_RE.finditer(text):
        val = m.group(0).strip()
        if val not in results:
            results.append(val)
    return results
