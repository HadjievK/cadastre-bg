"use client";

import { useEffect, useRef, useState } from "react";

interface Props {
  open: boolean;
  onClose: () => void;
}

type Status = "idle" | "submitting" | "success" | "error";

export function WaitlistDialog({ open, onClose }: Props) {
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [errorMessage, setErrorMessage] = useState("");
  const dialogRef = useRef<HTMLDivElement>(null);

  // Reset on open.
  useEffect(() => {
    if (open) {
      setStatus("idle");
      setEmail("");
      setErrorMessage("");
    }
  }, [open]);

  // Escape-to-close.
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  const submit = async () => {
    if (!email.trim()) {
      setErrorMessage("Въведете email адрес.");
      setStatus("error");
      return;
    }
    setStatus("submitting");
    try {
      const res = await fetch("/api/waitlist", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ email: email.trim() }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.error ?? "Възникна грешка при записа.");
      }
      setStatus("success");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Възникна грешка.");
      setStatus("error");
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="waitlist-title"
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      style={{ background: "rgba(32,30,26,0.55)" }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={dialogRef}
        className="w-full max-w-[440px] bg-card border-2 border-ink rounded-lg shadow-brutal p-7 flex flex-col gap-4"
      >
        <div className="flex items-baseline justify-between">
          <span
            id="waitlist-title"
            className="font-display font-bold text-[22px]"
          >
            Заявка за реален анализ
          </span>
          <button
            onClick={onClose}
            aria-label="Затвори"
            className="text-ink-muted hover:text-ink text-lg leading-none"
          >
            ✕
          </button>
        </div>

        {status !== "success" && (
          <>
            <p className="m-0 text-data text-ink-secondary text-pretty">
              Ще ви пуснем достъп до реални анализи веднага щом свържем данните
              с кадастъра. Без спам, без разкази — само едно съобщение когато е готово.
            </p>
            <div className="flex flex-col gap-2">
              <label className="sr-only" htmlFor="wl-email">
                Email
              </label>
              <input
                id="wl-email"
                type="email"
                autoFocus
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && status !== "submitting") submit();
                }}
                placeholder="you@example.com"
                className="w-full bg-cream border border-rule rounded-md px-4 py-3 text-base focus:border-ink"
                disabled={status === "submitting"}
              />
              {status === "error" && (
                <span className="text-data text-flag-high">
                  {errorMessage}
                </span>
              )}
            </div>
            <button
              onClick={submit}
              disabled={status === "submitting"}
              className="w-full bg-ink text-cream font-semibold py-3 rounded-md hover:bg-brand transition-colors disabled:opacity-60"
            >
              {status === "submitting" ? "Записване…" : "Запиши ме"}
            </button>
            <p className="m-0 font-mono text-micro text-ink-faint">
              Правно основание: чл. 6, ал. 1, б. „а“ ОРЗД (съгласие). Можете да
              се отпишете по всяко време.
            </p>
          </>
        )}

        {status === "success" && (
          <div className="flex flex-col gap-3">
            <p className="m-0 text-lede">Записахме ви. 👌</p>
            <p className="m-0 text-data text-ink-secondary">
              Ще получите email когато реалните анализи са готови. Ако междувременно
              намерите bug или искате feature — просто отговорете на welcome-а.
            </p>
            <button
              onClick={onClose}
              className="mt-2 self-start font-mono text-meta text-brand"
            >
              Затвори →
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
