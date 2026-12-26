import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => ({
  resolve: {
    alias: {
      "@": new URL("./src", import.meta.url).pathname.replace(/^\/(\w:)/, "$1"),
    },
  },
  server: {
    port: 3000,
    proxy: {
      "/api": {
        target: new URL(
          loadEnv(mode, ".").VITE_API_BASE_URL || "http://127.0.0.1:8000/api/",
        ).origin,
        changeOrigin: true,
      },
    },
  },
}));
