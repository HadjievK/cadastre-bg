"use client";

import { useMemo } from "react";
import type { Mode, Property } from "@/app/lib/types";

interface Props {
  properties: Property[];
  query: string;
  onQueryChange: (q: string) => void;
  onSelect: (id: string) => void;
  onOpenWaitlist: () => void;
  mode: Mode;
}

const MODE_LABEL: Record<Mode, string> = {
  buyer: "купувач / B2C",
  broker: "брокер / B2B",
};

export function SearchScreen({
  properties,
  query,
  onQueryChange,
  onSelect,
  onOpenWaitlist,
  mode,
}: Props) {
  const matches = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return properties;
    return properties.filter(
      (p) => p.id.includes(q) || p.addr.toLowerCase().includes(q),
    );
  }, [query, properties]);

  const noResults = query.trim().length > 0 && matches.length === 0;
  const heading = query.trim()
    ? `Съвпадения — ${matches.length}`
    : "Примерни имоти · Малинова долина";

  return (
    <div className="min-h-screen flex flex-col bg-cream bg-brand-grid">
      <header className="flex items-center justify-between px-10 py-[22px]">
        <div className="flex items-baseline gap-[10px]">
          <span className="font-display font-bold text-[24px] tracking-[0.02em]">
            недвижим<span className="text-brand">.ai</span>
          </span>
          <span className="font-mono text-micro text-ink-muted border border-rule rounded-[3px] px-[7px] py-[2px]">
            прототип
          </span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={onOpenWaitlist}
            className="font-mono text-meta font-semibold text-brand border border-brand/40 rounded-[3px] px-3 py-[3px] hover:bg-brand hover:text-cream transition-colors"
          >
            заявка за реален анализ →
          </button>
          <span className="text-data text-ink-muted">режим:</span>
          <span
            className="font-mono text-meta font-semibold rounded-[3px] px-[9px] py-[3px] border"
            style={{
              color: "#2E5641",
              background: "rgba(46,86,65,0.08)",
              borderColor: "rgba(46,86,65,0.25)",
            }}
          >
            {MODE_LABEL[mode]}
          </span>
        </div>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-6 pb-20 pt-10">
        <div className="w-full max-w-[720px] flex flex-col gap-7">
          <div className="flex flex-col gap-3 text-center">
            <h1 className="m-0 font-display font-bold text-hero">
              Due-diligence на имот
              <br />
              за <span className="text-brand">40 секунди</span>
            </h1>
            <p className="m-0 text-lede text-ink-secondary text-pretty">
              Официални данни от кадастъра на България. История на
              собствеността, профил на сградата, червени флагове — преди да
              подпишете каквото и да е.
            </p>
          </div>

          <div className="flex flex-col gap-[10px]">
            <label className="sr-only" htmlFor="cadastre-search">
              Адрес или кадастрален идентификатор
            </label>
            <div className="flex items-center gap-3 bg-card border-2 border-ink rounded-md pl-5 pr-[6px] py-[6px] shadow-brutal">
              <span className="font-mono text-brand font-semibold text-[15px]">
                ›
              </span>
              <input
                id="cadastre-search"
                value={query}
                onChange={(e) => onQueryChange(e.target.value)}
                placeholder="Адрес или кадастрален идентификатор…"
                className="flex-1 border-none bg-transparent font-sans text-[17px] text-ink py-[10px]"
              />
              <span className="font-mono text-micro text-ink-faint pr-[10px]">
                68134.****.***
              </span>
            </div>
            {noResults && (
              <div className="text-data text-ink-muted px-1 py-2">
                Няма съвпадения в демо данните — опитайте „Малинова долина“ или
                изберете имот отдолу.
              </div>
            )}
          </div>

          <div className="flex flex-col gap-[10px]">
            <div className="font-mono text-micro uppercase tracking-[0.14em] text-ink-muted">
              {heading}
            </div>
            <div className="flex flex-col gap-[10px]">
              {matches.map((p) => (
                <button
                  key={p.id}
                  onClick={() => onSelect(p.id)}
                  className="flex items-center gap-[18px] w-full text-left bg-card border border-rule rounded-md px-5 py-4 cursor-pointer transition-[transform,border-color] duration-150 hover:border-brand hover:translate-x-1"
                >
                  <div
                    className="w-11 h-11 rounded-[4px] border border-rule-stronger flex items-center justify-center font-display font-bold text-base text-ink-soft flex-shrink-0"
                    style={{ background: p.thumbBg }}
                  >
                    {p.floorTag}
                  </div>
                  <div className="flex-1 flex flex-col gap-[3px] min-w-0">
                    <div className="font-semibold text-base text-ink">
                      {p.addr}
                    </div>
                    <div className="font-mono text-meta text-ink-muted">
                      {p.id} · {p.area} м² · {p.built} г.
                    </div>
                  </div>
                  <div className="font-mono text-meta font-semibold text-brand whitespace-nowrap">
                    анализ →
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-3 gap-[14px] mt-3">
            {[
              "Търсите по адрес или идентификатор от обявата",
              "Агентът чете кадастъра: собственост, сграда, съседи",
              "Получавате доклад с оценка на риска 0–100",
            ].map((desc, i) => (
              <div
                key={i}
                className="flex flex-col gap-1 border-t-2 border-ink pt-[10px]"
              >
                <span className="font-mono text-micro text-brand font-semibold">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <span className="text-data text-ink-secondary text-pretty">
                  {desc}
                </span>
              </div>
            ))}
          </div>
        </div>
      </main>

      <footer className="px-10 py-[18px] flex justify-between font-mono text-micro text-ink-faint">
        <span>данни: КАИС OpenData · АГКК</span>
        <span>cadastre-mcp v0.1</span>
      </footer>
    </div>
  );
}
