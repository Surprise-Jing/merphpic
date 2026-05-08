import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    proxy: {
      "/analyze": { target: "http://localhost:8000", timeout: 120000 },
      "/concepts": { target: "http://localhost:8000", timeout: 120000 },
      "/generate": { target: "http://localhost:8000", timeout: 300000 },
      "/outputs": "http://localhost:8000",
    },
  },
});
