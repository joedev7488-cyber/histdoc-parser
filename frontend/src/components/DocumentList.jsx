export default function DocumentList({ documents, onSelect, selectedId }) {
  if (!documents || documents.length === 0) return null;

  return (
    <div style={styles.container}>
      <h3 style={styles.heading}>Previous Documents</h3>
      <ul style={styles.list}>
        {documents.map((doc) => (
          <li
            key={doc.id}
            style={{
              ...styles.item,
              ...(doc.id === selectedId ? styles.selected : {}),
            }}
            onClick={() => onSelect(doc.id)}
          >
            <span style={styles.icon}>📄</span>
            <div style={styles.meta}>
              <span style={styles.name}>{doc.filename}</span>
              <span style={styles.date}>
                {new Date(doc.created_at).toLocaleDateString()}
              </span>
            </div>
            {doc.persons.length > 0 && (
              <span style={styles.tag}>{doc.persons[0]}</span>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}

const styles = {
  container: {
    background: "rgba(255,255,255,0.5)",
    borderRadius: 10,
    padding: "16px 18px",
    border: "1px solid #d4c8a8",
  },
  heading: {
    fontSize: 14,
    fontWeight: 700,
    color: "#7a6a50",
    textTransform: "uppercase",
    letterSpacing: "0.05em",
    marginBottom: 12,
  },
  list: { listStyle: "none", display: "flex", flexDirection: "column", gap: 6 },
  item: {
    display: "flex",
    alignItems: "center",
    gap: 10,
    padding: "8px 12px",
    borderRadius: 8,
    cursor: "pointer",
    border: "1px solid transparent",
    transition: "background 0.15s",
  },
  selected: {
    background: "#f0e9d4",
    border: "1px solid #c8b870",
  },
  icon: { fontSize: 20, flexShrink: 0 },
  meta: { flex: 1, display: "flex", flexDirection: "column" },
  name: { fontSize: 13, fontWeight: 600, color: "#2a1a0a" },
  date: { fontSize: 11, color: "#999" },
  tag: {
    fontSize: 11,
    background: "#e8d9a0",
    borderRadius: 4,
    padding: "2px 8px",
    color: "#5a3e00",
    whiteSpace: "nowrap",
    maxWidth: 120,
    overflow: "hidden",
    textOverflow: "ellipsis",
  },
};
