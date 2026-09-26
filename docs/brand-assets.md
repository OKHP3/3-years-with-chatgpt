# Publication brand assets

The web edition keeps its existing cream, ink, orange, and lime palette. The
social artwork uses an original orbital timeline for the 2022–2025 publication;
it does not reuse the Glee-fully characters or artwork from the reference pages.

## Files

- `public/social-preview.png` — 1280 × 640 Open Graph, X/Twitter, and GitHub social-preview artwork. The editable vector source is `public/social-preview.svg`.
- `screenshots/replit-project-cover.jpg` — desktop capture for the Replit project spotlight/cover image.
- `public/icons/app-icon-192.png` and `public/icons/app-icon-512.png` — installable app icons.
- `public/icons/app-icon-maskable-512.png` — maskable pinned-app icon.
- `public/icons/apple-touch-icon.png` — iOS home-screen icon.
- `public/icons/favicon-16.png`, `public/icons/favicon-32.png`, and `public/favicon.ico` — browser favicons.
- `public/icons/mstile-150.png` and `public/icons/safari-pinned-tab.svg` — pinned browser/app icons.
- `public/icons/avatar-512.png` — square brand avatar for profile surfaces.
- `public/site.webmanifest` — PWA name, scope, theme, and icon declarations.
- `public/robots.txt` and `public/sitemap.xml` — indexing and sitemap declarations for the single-page edition.

## Account-level image settings

The repository contains the upload-ready files, but GitHub and Replit store
their social-preview and project-cover images in account-level settings:

- GitHub: upload `public/social-preview.png` in the repository's social preview
  settings.
- Replit app icon: choose `public/icons/app-icon-512.png` in the Project Editor.
- Replit cover: upload `screenshots/replit-project-cover.jpg` from the project's
  spotlight page.

## Analytics

The SPA sends an initial GA4 page view and a virtual page view when its section
hash changes. Set the public `VITE_GA_MEASUREMENT_ID` build variable to the
property's `G-...` Measurement ID. GitHub Pages reads it from the repository's
Actions variables. A Replit production build must receive the same public
environment variable. No ID is embedded until the owner supplies the intended
property.

The canonical and social URLs currently target the configured GitHub Pages
path (`https://okhp3.github.io/3-years-with-chatgpt/`). The deployment service
currently reports no active Replit deployment, and GitHub Pages has not yet
responded at that URL; update the URLs if the publication will use another
production domain.