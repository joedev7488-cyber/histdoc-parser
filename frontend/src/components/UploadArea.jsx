import { useRef, useState } from "react";

const ACCEPTED = ".png,.jpg,.jpeg,.tiff,.pdf";

export default function UploadArea({ onUpload, loading }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function handleFiles(files) {
    if (!files || files.length === 0) return;
    const file = files[0];
    onUpload(file);
  }

  function onDrop(e) {
    e.preventDefault();
    setDragging(false);
    handleFiles(e.dataTransfer.files);
  }

  return (
    <div style={styles.wrapper}>
      <div
        style={{ ...styles.dropzone, ...(dragging ? styles.dragging : {}) }}
        onClick={() => !loading && inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED}
          style={{ display: "none" }}
          onChange={(e) => handleFiles(e.target.files)}
        />
        {loading ? (
          <div style={styles.spinnerWrap}>
            <div style={styles.spinner} />
            <p style={styles.hint}>Processing document…</p>
          </div>
        ) : (
          <>
            <div style={styles.icon}>📜</div>
            <p style={styles.label}>
              Drop a document here or <span style={styles.link}>browse</span>
            </p>
            <p style={styles.hint}>PNG, JPG, TIFF or PDF — max 20 MB</p>
          </>
        )}
      </div>
    </div>
  );
}

const styles = {
  wrapper: {
    width: "100%",
    maxWidth: 560,
    margin: "0 auto",
  },
  dropzone: {
    border: "2px dashed #8b6914",
    borderRadius: 12,
    padding: "48px 24px",
    textAlign: "center",
    cursor: "pointer",
    background: "rgba(255,255,255,0.5)",
    transition: "background 0.2s, border-color 0.2s",
  },
  dragging: {
    background: "rgba(139,105,20,0.1)",
    borderColor: "#5a3e00",
  },
  icon: { fontSize: 48, marginBottom: 12 },
  label: { fontSize: 17, fontWeight: 600, marginBottom: 6 },
  link: { color: "#7a5200", textDecoration: "underline" },
  hint: { fontSize: 13, color: "#7a6a50", marginTop: 4 },
  spinnerWrap: { display: "flex", flexDirection: "column", alignItems: "center", gap: 12 },
  spinner: {
    width: 36,
    height: 36,
    border: "4px solid #d4b870",
    borderTopColor: "#7a5200",
    borderRadius: "50%",
    animation: "spin 0.8s linear infinite",
  },
};

// Inject keyframe
const styleSheet = document.createElement("style");
styleSheet.textContent = `@keyframes spin { to { transform: rotate(360deg); } }`;
document.head.appendChild(styleSheet);
