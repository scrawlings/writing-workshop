import { resolve } from "node:path";
import { defineConfig } from "vitest/config";

const root = import.meta.dirname;

export default defineConfig({
  build: {
    outDir: "dist",
    rollupOptions: {
      // ADR-0003: multi-page app, one HTML entry per page, no client router.
      input: {
        main: resolve(root, "index.html"),
        login: resolve(root, "login.html"),
        editor: resolve(root, "editor.html"),
      },
    },
  },
  server: {
    proxy: {
      "/api": {
        target: "https://127.0.0.1:8443",
        changeOrigin: true,
        secure: false,
      },
    },
  },
  test: {
    environment: "node",
  },
});
