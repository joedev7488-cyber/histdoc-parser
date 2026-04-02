import json
import os
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import (
    DocumentRecord,
    DocumentSummary,
    ExtractedFields,
    ParseRequest,
    ParseResponse,
    UploadResponse,
)
from .ocr import run_ocr, save_upload
from .nlp_parser import extract_fields

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HistDoc Parser",
    description="OCR + NLP pipeline for historical land deeds and documents",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "/app/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Serve uploaded files so the frontend can display original images
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

ALLOWED_TYPES = {
    "image/png", "image/jpeg", "image/jpg", "image/tiff",
    "application/pdf",
}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Accept an image (PNG/JPG) or PDF, run Tesseract OCR,
    persist the record, and return the raw transcription.
    """
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {file.content_type}. "
                   f"Accepted: PNG, JPG, TIFF, PDF.",
        )

    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 20 MB limit.")

    # Persist to disk
    image_path = save_upload(file_bytes, file.filename or "upload")

    # OCR
    raw_text = run_ocr(file_bytes, file.filename or "upload")

    # Store in DB (parse happens on /parse)
    record = DocumentRecord(
        filename=file.filename or "upload",
        raw_text=raw_text,
        image_path=image_path,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return UploadResponse(
        doc_id=record.id,
        filename=record.filename,
        raw_text=raw_text,
    )


@app.post("/parse", response_model=ParseResponse)
def parse_document(
    body: ParseRequest,
    db: Session = Depends(get_db),
):
    """
    Run NLP extraction on raw text (or an existing doc by ID).
    Stores extracted fields back to the document record.
    """
    raw_text: str = ""

    if body.doc_id is not None:
        record = db.query(DocumentRecord).filter(DocumentRecord.id == body.doc_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Document not found.")
        raw_text = record.raw_text or ""
    elif body.raw_text:
        raw_text = body.raw_text
    else:
        raise HTTPException(status_code=422, detail="Provide doc_id or raw_text.")

    fields = extract_fields(raw_text)

    # Persist extracted fields if we have a DB record
    if body.doc_id is not None and record:
        record.extracted_json = json.dumps(fields.model_dump())
        db.commit()

    return ParseResponse(
        doc_id=body.doc_id,
        raw_text=raw_text,
        extracted=fields,
    )


@app.get("/documents", response_model=List[DocumentSummary])
def list_documents(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Return all processed documents with their extracted fields."""
    records = (
        db.query(DocumentRecord)
        .order_by(DocumentRecord.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    summaries = []
    for r in records:
        extracted = r.extracted or {}
        summaries.append(
            DocumentSummary(
                id=r.id,
                filename=r.filename,
                created_at=r.created_at,
                persons=extracted.get("persons", []),
                dates=extracted.get("dates", []),
                places=extracted.get("places", []),
                acreage=extracted.get("acreage", []),
                boundaries=extracted.get("boundaries", []),
                deed_numbers=extracted.get("deed_numbers", []),
                has_raw_text=bool(r.raw_text),
            )
        )
    return summaries


@app.get("/documents/{doc_id}", response_model=ParseResponse)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    """Retrieve full detail for a single document."""
    record = db.query(DocumentRecord).filter(DocumentRecord.id == doc_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Document not found.")

    extracted = record.extracted
    if extracted:
        fields = ExtractedFields(**extracted)
    else:
        fields = ExtractedFields()

    return ParseResponse(
        doc_id=record.id,
        raw_text=record.raw_text or "",
        extracted=fields,
    )
