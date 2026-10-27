# Replit setup

This repository includes a static Vite SPA for the *3 Years with ChatGPT* publication.

## Run

Use the `Project` workflow, which starts `Start application`, or run:

```bash
npm run dev
```

The command first runs the dependency-free Python content generator, then starts Vite on `0.0.0.0` using Replit's `PORT` value (or port 5000 locally).

## Validate

```bash
npm run test:publication
npm run check
npm run build
npm run check:publication
```

The production build uses `/3-years-with-chatgpt/` as its configured base path. No Pages deployment workflow is configured. The publication validator checks `404.html` when present; its optional `--require-404` flag requires that fallback artifact. These checks validate build output and do not deploy it.
