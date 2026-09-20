import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  base: process.env.NODE_ENV === "production" ? "/3-years-with-chatgpt/" : "/",
  server: {
    host: "0.0.0.0",
    port: Number(process.env.PORT) || 5000,
    allowedHosts: true,
  },
});