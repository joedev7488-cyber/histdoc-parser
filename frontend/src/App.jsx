import { useState, useEffect, useCallback } from "react";
import UploadArea from "./components/UploadArea.jsx";
import DocumentView from "./components/DocumentView.jsx";
import DocumentList from "./components/DocumentList.jsx";
import { uploadDocument, parseDocument, listDocuments } from "./api.js";

const API_BASE = import.meta.env.VITE_API_URL || "";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [currentDoc, setCurrentDoc] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [selectedId, setSelectedId] = useState(null);

  const fetchDocuments = useCallback(async () => {
    try {
      const docs = await listDocuments();
      setDocuments(docs);
    } catch {
      // Non-fatal — backend may not be up yet
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  async function handleUpload(file) {
    setLoading(true);
    setError(null);
    try {
      // 1. OCR
      const uploadResult = await uploadDocument(file);
      // 2. NLP parse
      const parseResult = await parseDocument(uploadResult.doc_id);

      setCurrentDoc({
        filename: uploadResult.filename,
        raw_text: uploadResult.raw_text,
        extracted: parseResult.extracted,
        image_url: `/uploads/${encodeURIComponent(uploadResult.filename)}`,
        doc_id: uploadResult.doc_id,
      });
      setSelectedId(uploadResult.doc_id);
      await fetchDocuments();
    } catch (err) {
      const msg =
        err?.response?.data?.detail ||
        err.message ||
        "Upload failed. Is the backend running?";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  async function handleSelectDoc(docId) {
    setSelectedId(docId);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/documents/${docId}`);
      const data = await res.json();
      const meta = documents.find((d) => d.id === docId);
      setCurrentDoc({
        filename: meta?.filename || `Document #${docId}`,
        raw_text: data.raw_text,
        extracted: data.extracted,
        image_url: meta ? `/uploads/${encodeURIComponent(meta.filename)}` : null,
        doc_id: docId,
      });
    } catch (err) {
      setError("Failed to load document.");
    }
  }

  return (
    <div style={styles.page}>
      {/* Header */}
      <header style={styles.header}>
        <div style={styles.headerInner}>
          <h1 style={styles.logo}>📜 HistDoc Parser</h1>
          <p style={styles.tagline}>
            OCR + NLP extraction for historical land deeds &amp; documents
          </p>
        </div>
      </header>

      <main style={styles.main}>
        {/* Upload panel */}
        <section style={styles.uploadSection}>
          <UploadArea onUpload={handleUpload} loading={loading} />
          {error && <div style={styles.error}>{error}</div>}
        </section>

        {/* Previous documents */}
        {documents.length > 0 && (
          <section style={styles.listSection}>
            <DocumentList
              documents={documents}
              onSelect={handleSelectDoc}
              selectedId={selectedId}
            />
          </section>
        )}

        {/* Side-by-side document view */}
        {currentDoc && (
          <section style={styles.docSection}>
            <DocumentView doc={currentDoc} />
          </section>
        )}

        {/* Empty state */}
        {!currentDoc && !loading && (
          <div style={styles.emptyState}>
            <p>Upload a PNG, JPG, TIFF or PDF to begin.</p>
            <p style={styles.emptyHint}>
              Try the sample deeds in <code>sample_docs/</code> — run{" "}
              <code>python generate_samples.py</code> to create them.
            </p>
          </div>
        )}
      </main>

      <footer style={styles.footer}>
        HistDoc Parser &mdash; Tesseract OCR + spaCy NLP
      </footer>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    display: "flex",
    flexDirection: "column",
    background: "linear-gradient(160deg, #f5f0e8 0%, #ede4cc 100%)",
  },
  header: {
    background: "rgba(60,35,0,0.93)",
    color: "#f5ecd0",
    padding: "18px 0",
    boxShadow: "0 2px 12px rgba(0,0,0,0.2)",
  },
  headerInner: {
    maxWidth: 1200,
    margin: "0 auto",
    padding: "0 24px",
  },
  logo: {
    fontSize: 28,
    fontWeight: 800,
    letterSpacing: "-0.5px",
    marginBottom: 2,
  },
  tagline: {
    fontSize: 14,
    color: "#c8b870",
    fontStyle: "italic",
  },
  main: {
    flex: 1,
    maxWidth: 1200,
    margin: "0 auto",
    padding: "32px 24px",
    width: "100%",
    display: "flex",
    flexDirection: "column",
    gap: 28,
  },
  uploadSection: {},
  listSection: {},
  docSection: {},
  error: {
    marginTop: 12,
    background: "#fdecea",
    border: "1px solid #f5c6cb",
    borderRadius: 8,
    padding: "10px 14px",
    color: "#721c24",
    fontSize: 14,
    maxWidth: 560,
    margin: "12px auto 0",
  },
  emptyState: {
    textAlign: "center",
    color: "#7a6a50",
    padding: "32px 0",
    fontSize: 16,
    lineHeight: 1.8,
  },
  emptyHint: {
    fontSize: 13,
    color: "#999",
    marginTop: 8,
  },
  footer: {
    textAlign: "center",
    padding: "16px",
    fontSize: 12,
    color: "#bba870",
    borderTop: "1px solid #ddd0b0",
  },
};
