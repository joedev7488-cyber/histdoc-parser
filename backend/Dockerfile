FROM python:3.11-slim

# System deps: build tools (needed to compile spaCy Cython extensions on arm64),
# Tesseract, Poppler (for pdf2image), and language data
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-dev \
    tesseract-ocr \
    tesseract-ocr-eng \
    poppler-utils \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

COPY . .

RUN mkdir -p /app/uploads

ENV UPLOAD_DIR=/app/uploads
ENV DATABASE_URL=sqlite:////app/data/histdoc.db

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
