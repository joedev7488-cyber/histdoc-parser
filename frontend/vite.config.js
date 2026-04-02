import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      "/upload": "http://backend:8000",
      "/parse": "http://backend:8000",
      "/documents": "http://backend:8000",
      "/uploads": "http://backend:8000",
      "/health": "http://backend:8000",
    },
  },
});
