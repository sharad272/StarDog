import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite config for the Knowledge Graph Explorer UI.
//
// - `npm run dev` starts a dev server on :5173 and proxies /api/* calls to the
//   FastAPI backend on :8000 (start the backend separately with uvicorn).
// - `npm run build` produces a static `dist/` folder that backend/main.py
//   serves directly - no Node.js is required at all to just RUN the app on
//   another machine, only to develop/rebuild the frontend.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
  },
});
