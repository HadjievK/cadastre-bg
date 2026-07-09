import { NextResponse } from "next/server";

/**
 * MVP waitlist endpoint.
 *
 * Currently: validates the email shape and logs to stdout. No storage.
 *
 * On first real deploy, swap in one of:
 *   1. Resend + Airtable / Google Sheets (5 min setup, no infra)
 *   2. Cloudflare KV (simplest key-value)
 *   3. Postgres via Neon/Supabase (when we also need auth)
 *
 * Whichever you pick, keep this endpoint's response shape — the client only
 * cares about 2xx vs 4xx/5xx.
 *
 * Rate limiting is not implemented here. On Vercel, add a middleware.ts
 * with @upstash/ratelimit before opening the domain publicly.
 */

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export async function POST(req: Request) {
  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json(
      { error: "Невалиден JSON." },
      { status: 400 },
    );
  }

  const email =
    typeof body === "object" && body !== null && "email" in body
      ? String((body as { email: unknown }).email ?? "").trim()
      : "";

  if (!email || !EMAIL_RE.test(email) || email.length > 320) {
    return NextResponse.json(
      { error: "Невалиден email адрес." },
      { status: 400 },
    );
  }

  // TODO: replace with real persistence. For now, log to Vercel logs so we
  // can see signups during the soft-launch phase.
  console.log(
    JSON.stringify({
      event: "waitlist_signup",
      email,
      ts: new Date().toISOString(),
      ua: req.headers.get("user-agent"),
      ip: req.headers.get("x-forwarded-for") ?? null,
    }),
  );

  return NextResponse.json({ ok: true }, { status: 200 });
}
