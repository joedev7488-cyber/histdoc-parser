import axios from "axios";

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 60000,
});

export async function uploadDocument(file) {
  const form = new FormData();
  form.append("file", file);
  const { data } = await API.post("/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data; // { doc_id, filename, raw_text }
}

export async function parseDocument(docId) {
  const { data } = await API.post("/parse", { doc_id: docId });
  return data; // { doc_id, raw_text, extracted }
}

export async function listDocuments() {
  const { data } = await API.get("/documents");
  return data;
}

export async function getDocument(docId) {
  const { data } = await API.get(`/documents/${docId}`);
  return data;
}
