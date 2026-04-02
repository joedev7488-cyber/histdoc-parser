# HistDoc Parser

A document processing pipeline for scanned and handwritten historical documents. Uploads an image or PDF, runs Tesseract OCR, then extracts structured entities (persons, dates, places, acreage, boundary descriptions, deed numbers) via spaCy NER + regex.

## Quick start

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs

## Generating sample test images

```bash
cd sample_docs
pip install Pillow
python generate_samples.py
```

This produces three PNG images:

| File | Description |
|---|---|
| `deed_clean.png` | Clean parchment-style handwritten deed (Lancaster Co., PA, 1842) |
| `deed_typed.png` | Typewritten conveyance deed (Albemarle Co., VA, 1887) |
| `deed_noisy.png` | Degraded/noisy scan simulation (Georgia land grant, 1801) |

Upload any of these via the UI to test the full pipeline.

## API reference

### `POST /upload`
Accepts a multipart file upload (PNG, JPG, TIFF, PDF ≤ 20 MB).
Runs Tesseract OCR and stores the result. Returns:
```json
{ "doc_id": 1, "filename": "deed_clean.png", "raw_text": "THIS INDENTURE..." }
```

### `POST /parse`
Runs NLP extraction on an existing document or raw text.
Body: `{ "doc_id": 1 }` or `{ "raw_text": "..." }`
Returns:
```json
{
  "doc_id": 1,
  "raw_text": "...",
  "extracted": {
    "persons": ["John William Hartley", "Samuel Ezra Bowen"],
    "dates": ["fifteenth day of March", "1842"],
    "places": ["Lancaster County", "Pennsylvania"],
    "acreage": ["240 acres"],
    "boundaries": ["North: lands of Thomas Greenfield", "East: Mill Creek"],
    "deed_numbers": ["Deed Number 4471"]
  }
}
```

### `GET /documents`
List all processed documents (most recent first). Supports `?skip=0&limit=50`.

### `GET /documents/{id}`
Full detail for a single document.

---

## Architecture

```
Browser (React/Vite)
    │
    ├── POST /upload   → OCR module (pytesseract + Pillow/pdf2image)
    ├── POST /parse    → NLP module (spaCy en_core_web_sm + regex)
    └── GET  /documents → SQLite via SQLAlchemy
```

The `/upload` endpoint writes the file to a Docker volume so the frontend can fetch it back for the side-by-side image view.

---

## Tesseract vs. Transkribus — when to use each

### Tesseract OCR

**Best for:**
- Printed or typed documents (19th–20th century onward)
- Clean, high-contrast scans
- Local/offline processing with no API dependency
- Fast iteration and no cost

**Pros:**
- Free, open source, runs entirely on-premises
- Solid accuracy on typed text with PSM tuning
- Easy to containerize (one `apt-get install tesseract-ocr`)

**Cons:**
- Struggles with cursive or secretary-hand scripts (pre-1800)
- No historical handwriting models out of the box
- Accuracy degrades badly on damaged, faded, or crumpled pages
- No layout analysis for multi-column period documents

---

### Transkribus (REST API / AI model platform)

**Best for:**
- Genuine historical handwriting (17th–19th century cursive, secretary hand, etc.)
- Projects requiring high transcription fidelity across a large corpus
- Documents where layout, line segmentation, and abbreviation expansion matter

**Pros:**
- Purpose-built for historical handwriting with pretrained HTR (Handwritten Text Recognition) models
- Models trained on specific document types (e.g., parish registers, notarial deeds, plantation records)
- Active community of models on the Transkribus model hub
- Handles complex layouts (tables, marginalia, interlinear corrections)

**Cons:**
- Requires a paid subscription for large-scale use (free tier is limited)
- Introduces an external API dependency and data-privacy considerations
- Slower turnaround than a local Tesseract call
- Overkill for clean typed documents — Tesseract wins on speed/cost there

---

### Swapping Tesseract for the Transkribus REST API

Replace the `run_ocr()` function in `backend/app/ocr.py`:

```python
import os
import requests

TRANSKRIBUS_API   = "https://transkribus.eu/TrpServer/rest"
TRANSKRIBUS_USER  = os.getenv("TRANSKRIBUS_USER")
TRANSKRIBUS_PASS  = os.getenv("TRANSKRIBUS_PASS")
TRANSKRIBUS_MODEL = os.getenv("TRANSKRIBUS_MODEL_ID", "39995")  # public HTR+ model


def run_ocr(file_bytes: bytes, filename: str) -> str:
    # 1. Authenticate
    session = requests.Session()
    login = session.post(
        f"{TRANSKRIBUS_API}/auth/login",
        data={"user": TRANSKRIBUS_USER, "pw": TRANSKRIBUS_PASS},
    )
    login.raise_for_status()

    # 2. Upload image to a Transkribus collection/document
    #    (omitted for brevity — see Transkribus REST docs for
    #     createDocument + uploadPageImage endpoints)

    # 3. Trigger HTR job
    job = session.post(
        f"{TRANSKRIBUS_API}/recognition/{collection_id}/htrResult",
        json={"docId": doc_id, "pageList": {"pages": [{"pageNr": 1}]},
              "modelId": int(TRANSKRIBUS_MODEL)},
    )
    job_id = job.json()["jobId"]

    # 4. Poll until done, then fetch PAGE XML transcript
    #    parse the <TextLine> / <Unicode> elements for plain text
    return _poll_and_extract(session, job_id, collection_id, doc_id)
```

Add to `docker-compose.yml` under `backend.environment`:
```yaml
- TRANSKRIBUS_USER=your@email.com
- TRANSKRIBUS_PASS=yourpassword
- TRANSKRIBUS_MODEL_ID=39995
```

The rest of the pipeline (spaCy NLP, React UI, database) is unchanged.

**Rule of thumb:** use Tesseract for typed documents and rapid prototyping; switch to Transkribus when you hit a wall on handwriting accuracy or need to process 18th-century cursive at scale.
