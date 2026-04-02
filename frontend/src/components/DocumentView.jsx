import ExtractedFields from "./ExtractedFields.jsx";

const API_BASE = import.meta.env.VITE_API_URL || "";

export default function DocumentView({ doc }) {
  if (!doc) return null;

  const { filename, raw_text, extracted, image_url } = doc;
  const jsonPayload = JSON.stringify(extracted, null, 2);

  return (
    <div style={styles.wrapper}>
      <div style={styles.titleRow}>
        <h2 style={styles.filename}>📄 {filename}</h2>
      </div>

      <div style={styles.columns}>
        {/* Left: original image + raw OCR text */}
        <div style={styles.left}>
          {image_url && (
            <div style={styles.imageWrap}>
              <h3 style={styles.sectionLabel}>Original Document</h3>
              <img
                src={`${API_BASE}${image_url}`}
                alt="Uploaded document"
                style={styles.image}
              />
            </div>
          )}
          <div style={styles.rawWrap}>
            <h3 style={styles.sectionLabel}>Raw OCR Transcription</h3>
            <pre style={styles.rawText}>{raw_text || "No text extracted."}</pre>
          </div>
        </div>

        {/* Right: extracted structured fields */}
        <div style={styles.right}>
          <ExtractedFields extracted={extracted || {}} jsonPayload={jsonPayload} />
        </div>
      </div>
    </div>
  );
}

const styles = {
  wrapper: {
    background: "rgba(255,255,255,0.7)",
    borderRadius: 14,
    padding: "24px 28px",
    border: "1px solid #d4c8a8",
    boxShadow: "0 2px 16px rgba(0,0,0,0.07)",
  },
  titleRow: {
    marginBottom: 20,
    borderBottom: "1px solid #e0d5bb",
    paddingBottom: 12,
  },
  filename: { fontSize: 18, color: "#3a2000", wordBreak: "break-all" },
  columns: {
    display: "grid",
    gridTemplateColumns: "minmax(0,1fr) minmax(0,1fr)",
    gap: 24,
  },
  left: { display: "flex", flexDirection: "column", gap: 16 },
  right: {},
  sectionLabel: {
    fontSize: 13,
    fontWeight: 700,
    textTransform: "uppercase",
    letterSpacing: "0.05em",
    color: "#7a6a50",
    marginBottom: 8,
  },
  imageWrap: {},
  image: {
    width: "100%",
    borderRadius: 8,
    border: "1px solid #ccc",
    objectFit: "contain",
    maxHeight: 400,
    background: "#fff",
  },
  rawWrap: {},
  rawText: {
    fontFamily: "'Courier New', monospace",
    fontSize: 12,
    lineHeight: 1.6,
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
    background: "#f9f6ef",
    border: "1px solid #e0d5bb",
    borderRadius: 8,
    padding: "12px 14px",
    maxHeight: 360,
    overflowY: "auto",
    color: "#2a1a0a",
  },
};
