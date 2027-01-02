import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Телефонна збірка (npm run phone) — статичний сайт для GitHub Pages у docs/
const HEAD = `<base href="./" />
    <meta name="robots" content="noindex" />
    <meta name="description" content="Розрахунок і ведення P2P-угод. Дані лише на твоєму телефоні." />
    <meta name="apple-mobile-web-app-title" content="P2P Desk" />
    <meta name="mobile-web-app-capable" content="yes" />
    <meta name="apple-mobile-web-app-capable" content="yes" />
    <meta name="theme-color" content="#111213" />
    <link rel="manifest" href="manifest.webmanifest" />
    <link rel="apple-touch-icon" href="icon-180.png" />`;

export default defineConfig(({ mode }) => {
  const phone = mode === "phone";
  return {
    base: phone ? "./" : "/",
    plugins: [react(), { name: "head", transformIndexHtml: (h) => h.replace("<!--phone-->", phone ? HEAD : "").replace(/\n\s*\n/g, "\n") }],
    build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 800, ...(phone ? { outDir: "../../docs", emptyOutDir: true } : {}) },
    server: { proxy: { "/api": "http://127.0.0.1:8787", "/login": "http://127.0.0.1:8787", "/ws": { target: "ws://127.0.0.1:8787", ws: true } } },
  };
});
