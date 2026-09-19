# Replit setup

This repository includes a static Vite SPA for the *3 Years with ChatGPT* publication.

## Run

Use the `web` workflow or run:

```bash
npm run dev
```

The command first runs the dependency-free Python content generator, then starts Vite on `0.0.0.0` using Replit's `PORT` value (or port 5000 locally).

## Validate

```bash
npm run check
npm run build
```

The production build uses `/3-years-with-chatgpt/` as its GitHub Pages base path. The GitHub Actions Pages workflow copies `dist/index.html` to `dist/404.html` for static fallback behavior.