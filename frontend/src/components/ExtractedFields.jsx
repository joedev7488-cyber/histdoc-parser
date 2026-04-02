import { useState } from "react";

const FIELD_META = [
  { key: "persons",      label: "Owner / Person",     icon: "👤", color: "#e8f4fd" },
  { key: "dates",        label: "Date",                icon: "📅", color: "#fef9e7" },
  { key: "places",       label: "Location / Place",   icon: "📍", color: "#eafaf1" },
  { key: "acreage",      label: "Acreage / Measure",  icon: "📐", color: "#fdf2f8" },
  { key: "boundaries",   label: "Boundary",            icon: "🧭", color: "#fef5e4" },
  { key: "deed_numbers", label: "Deed / Instrument #", icon: "🔢", color: "#f0f3fa" },
];

export default function ExtractedFields({ extracted, jsonPayload }) {
  const [copied, setCopied] = useState(false);

  function copyJson() {
    navigator.clipboard.writeText(jsonPayload).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  }

  const hasAny = FIELD_META.some((f) => extracted[f.key]?.length > 0);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>Extracted Fields</h2>
        <button
          onClick={copyJson}
          style={styles.copyBtn}
          title="Copy full JSON output"
        >
          {copied ? "✓ Copied!" : "Copy JSON"}
        </button>
      </div>

      {!hasAny && (
        <p style={styles.empty}>
          No entities extracted yet. Upload a document and run parse.
        </p>
      )}

      <div style={styles.grid}>
        {FIELD_META.map(({ key, label, icon, color }) => {
          const items = extracted[key] || [];
          return (
            <div key={key} style={{ ...styles.card, background: color }}>
              <div style={styles.cardHeader}>
                <span style={styles.cardIcon}>{icon}</span>
                <span style={styles.cardLabel}>{label}</span>
                <span style={styles.badge}>{items.length}</span>
              </div>
              {items.length === 0 ? (
                <p style={styles.none}>—</p>
              ) : (
                <ul style={styles.list}>
                  {items.map((item, i) => (
                    <li key={i} style={styles.item}>{item}</li>
                  ))}
                </ul>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

const styles = {
  container: { display: "flex", flexDirection: "column", gap: 16 },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
  },
  title: { fontSize: 20, fontWeight: 700, color: "#3a2000" },
  copyBtn: {
    padding: "6px 14px",
    background: "#7a5200",
    color: "#fff",
    border: "none",
    borderRadius: 6,
    cursor: "pointer",
    fontSize: 13,
    fontFamily: "inherit",
    transition: "background 0.15s",
  },
  empty: { color: "#888", fontStyle: "italic", fontSize: 14 },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
    gap: 12,
  },
  card: {
    borderRadius: 10,
    padding: "14px 16px",
    border: "1px solid rgba(0,0,0,0.07)",
    boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
  },
  cardHeader: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    marginBottom: 8,
  },
  cardIcon: { fontSize: 18 },
  cardLabel: { fontWeight: 600, fontSize: 13, color: "#4a3000", flex: 1 },
  badge: {
    background: "rgba(0,0,0,0.1)",
    borderRadius: 10,
    padding: "1px 8px",
    fontSize: 12,
    fontWeight: 700,
  },
  list: { listStyle: "none", display: "flex", flexDirection: "column", gap: 4 },
  item: {
    fontSize: 13,
    background: "rgba(255,255,255,0.6)",
    borderRadius: 4,
    padding: "3px 8px",
    color: "#2a1a0a",
    wordBreak: "break-word",
  },
  none: { color: "#aaa", fontSize: 13, fontStyle: "italic" },
};
