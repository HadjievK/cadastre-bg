# web — недвижим.ai

The public web app. Next.js 15 (App Router) + TypeScript + Tailwind CSS.

## Local development

```bash
cd web
npm install
npm run dev
# → http://localhost:3000
```

Type-check the whole codebase without emitting:

```bash
npm run typecheck
```

## Screens

- `SearchScreen` — landing + property search + waitlist CTA
- `AnalyzingScreen` — transient loading sequence styled as an agent's
  tool-call trace (~3.7s total)
- `ReportScreen` — the full due-diligence report (title + score, parcel
  map + ownership history, building health + neighbourhood mix, findings)
- `WaitlistDialog` — email capture that posts to `/api/waitlist`

All three screens live in `app/components/` and are composed by `app/page.tsx`
which holds the small screen-state machine.

## Data — currently mock, wired for real

`app/lib/mock-data.ts` contains three verbatim properties ported from the
design prototype. When the real backend arrives, replace this import with a
`fetch("/api/property/:id")` call — the `Property` type in `app/lib/types.ts`
is the response shape.

The backend will be a FastAPI service wrapping the same `cadastre-mcp`
DuckDB layer that the MCP server uses. See `../docs/ARCHITECTURE.md`.

## Deployment

**Recommended: Vercel.**

```bash
# From the repo root
cd web
npx vercel@latest link                 # first time only
npx vercel@latest deploy --prod
```

Or hook the repo up to Vercel via the dashboard — set the **Root Directory**
to `web` and it will auto-detect Next.js.

**Domain:** `nedvizhim.ai` (register first — Cloudflare or Namecheap both fine).
Add it in Vercel → Domains and follow the DNS instructions.

**Environment variables** — none required for the current MVP; the waitlist
endpoint logs to stdout. When you add real waitlist storage (Resend, Airtable,
Supabase, etc.), put the secrets in Vercel → Environment Variables.

**Analytics** — add Vercel Analytics via `@vercel/analytics` when you're
ready; for now the app has no telemetry.

## Design tokens

The Tailwind config (`tailwind.config.ts`) is the single source of truth for
brand colours, typography scale, spacing, and animations. If you're tempted
to add a colour or size inline, add it to the config instead.

Fonts (`Sofia Sans` / `Sofia Sans Condensed` / `IBM Plex Mono`) are loaded
via `next/font/google` in `app/layout.tsx` — this gives us self-hosted font
files with zero layout shift.

## What's intentionally not here yet

- Server-side property fetching (real backend)
- Authentication / user accounts
- Payment
- Broker mode toggle wired to auth
- Analytics
- Language switcher (English)
- Mobile-optimised layout — desktop only for v0, per the design brief

## Accessibility

- Keyboard navigation works throughout
- `prefers-reduced-motion` disables the analyzing spinner and fadeUp
- Score colours are supplemented by text labels (never colour-alone)
- The parcel SVG has `role="img"` + `aria-label`
- Modal dialog has `aria-modal` + Escape-to-close + focus trap on open

## Contributing style

- Types live in `app/lib/types.ts` — shared across components and future API
- Prefer Tailwind classes; fall back to inline `style={{}}` only for
  data-driven values (bar widths, dynamic colours)
- Copy in Bulgarian, in the sentence-cased voice from the design brief
- No emojis in production copy (design uses coloured shape indicators)
