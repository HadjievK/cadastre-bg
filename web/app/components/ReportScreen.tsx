"use client";

import type { Mode, Property } from "@/app/lib/types";
import { ParcelMap } from "./ParcelMap";
import { formatBGDate, scoreColor, scoreLabel } from "@/app/lib/scoring";

interface Props {
  property: Property;
  mode: Mode;
  onBack: () => void;
}

export function ReportScreen({ property, mode, onBack }: Props) {
  const color = scoreColor(property.score);
  const label = scoreLabel(property.score);
  const pct = `${property.score}%`;
  const isBroker = mode === "broker";
  const today = formatBGDate(new Date());

  return (
    <div className="min-h-screen bg-cream">
      <header
        className="sticky top-0 z-10 flex items-center justify-between px-10 py-[14px] border-b border-rule"
        style={{
          background: "rgba(246,243,236,0.92)",
          backdropFilter: "blur(8px)",
          WebkitBackdropFilter: "blur(8px)",
        }}
      >
        <div className="flex items-center gap-5">
          <button
            onClick={onBack}
            className="bg-transparent border border-rule-stronger rounded-[4px] px-[14px] py-[7px] font-sans text-sm font-semibold text-ink hover:border-brand hover:text-brand transition-colors"
          >
            ← Ново търсене
          </button>
          <span className="font-display font-bold text-[18px]">
            недвижим<span className="text-brand">.ai</span>
          </span>
        </div>
        <span className="font-mono text-micro text-ink-muted">
          доклад · {today}
        </span>
      </header>

      <main className="max-w-[1060px] mx-auto px-6 pt-9 pb-20 flex flex-col gap-[22px]">
        {/* Section 1: Title + score */}
        <section
          className="grid gap-[22px] animate-fadeUp"
          style={{ gridTemplateColumns: "1fr 300px" }}
        >
          <div className="bg-card border border-rule rounded-lg px-[30px] py-7 flex flex-col gap-[10px]">
            <span className="font-mono text-sm text-brand font-semibold">
              {property.id}
            </span>
            <h1 className="m-0 font-display font-bold text-h1">{property.addr}</h1>
            <div className="flex gap-6 flex-wrap mt-[6px]">
              <Stat label="Площ" value={`${property.area} м²`} />
              <Stat label="Етаж" value={property.floor} />
              <Stat label="Построена" value={`${property.built} г.`} />
              <Stat label="Предназначение" value={property.use} />
            </div>
          </div>

          <div
            className="rounded-lg px-[26px] py-6 flex flex-col justify-between gap-[14px]"
            style={{ background: "#201E1A", color: "#F6F3EC" }}
          >
            <span
              className="font-mono text-micro uppercase tracking-[0.14em]"
              style={{ color: "#A79E8C" }}
            >
              Оценка на риска
            </span>
            <div className="flex items-baseline gap-[10px]">
              <span
                className="font-display font-bold text-score"
                style={{ color }}
              >
                {property.score}
              </span>
              <span className="text-[15px]" style={{ color: "#A79E8C" }}>
                / 100
              </span>
            </div>
            <div className="flex flex-col gap-2">
              <div
                className="h-[6px] rounded-[3px] overflow-hidden"
                style={{ background: "rgba(246,243,236,0.15)" }}
              >
                <div
                  className="h-full rounded-[3px] barfill"
                  style={{ width: pct, background: color }}
                />
              </div>
              <span
                className="text-[15px] font-semibold"
                style={{ color }}
              >
                {label}
              </span>
            </div>
          </div>
        </section>

        {/* Section 2: Parcel map + ownership */}
        <section
          className="grid gap-[22px] animate-fadeUp"
          style={{
            gridTemplateColumns: "440px 1fr",
            animationDelay: "0.1s",
          }}
        >
          <div className="bg-card border border-rule rounded-lg px-6 py-[22px] flex flex-col gap-[14px]">
            <SectionTitle>Парцелът и съседите</SectionTitle>
            <ParcelMap parcels={property.parcels} />
            <div className="flex flex-wrap gap-3 text-meta text-ink-secondary">
              <LegendChip
                label="избран имот"
                fill="#E9BFB2"
                border="#B5432A"
                borderWidth={2}
              />
              <LegendChip
                label="физически лица"
                fill="#EAE3D2"
                border="#C9C1AE"
              />
              <LegendChip
                label="юридически лица"
                fill="#D3B078"
                border="#B08E52"
              />
              <LegendChip
                label="държавна / общинска"
                fill="#AEBBAA"
                border="#8FA08D"
              />
            </div>
          </div>

          <div className="bg-card border border-rule rounded-lg px-6 py-[22px] flex flex-col gap-1">
            <div className="flex items-baseline justify-between mb-[10px]">
              <SectionTitle>История на собствеността</SectionTitle>
              <span className="font-mono text-meta text-ink-muted">
                {property.churn}
              </span>
            </div>
            {property.owners.map((ow, i) => (
              <div
                key={i}
                className="flex gap-4 py-3 border-t border-rule-soft"
              >
                <div className="font-mono text-meta text-brand font-semibold w-[96px] flex-shrink-0 pt-[2px]">
                  {ow.period}
                </div>
                <div className="flex-1 flex flex-col gap-[2px]">
                  <span className="font-semibold text-[15px]">{ow.name}</span>
                  <span className="text-data text-ink-muted">
                    {ow.type} · {ow.doc}
                  </span>
                  {isBroker && (
                    <span className="font-mono text-micro text-ink-faint">
                      subject_hash: {ow.hash}
                    </span>
                  )}
                </div>
              </div>
            ))}
            <div className="mt-2 px-[14px] py-[10px] bg-note rounded-[5px] text-data text-ink-secondary text-pretty">
              {property.churnNote}
            </div>
          </div>
        </section>

        {/* Section 3: Building health + neighbourhood */}
        <section
          className="grid grid-cols-2 gap-[22px] animate-fadeUp"
          style={{ animationDelay: "0.2s" }}
        >
          <div className="bg-card border border-rule rounded-lg px-6 py-[22px] flex flex-col gap-[14px]">
            <SectionTitle>Здраве на сградата</SectionTitle>
            <div className="grid grid-cols-2 gap-[14px]">
              <BigStat
                value={String(property.building.units)}
                label="самостоятелни обекта"
              />
              <BigStat
                value={property.building.jur}
                label="собственост на фирми"
              />
              <BigStat
                value={property.building.churn}
                label="смени / имот (сграда)"
              />
              <BigStat
                value={property.building.state}
                label="държавна / общинска"
              />
            </div>
            <div className="px-[14px] py-[10px] bg-note rounded-[5px] text-data text-ink-secondary text-pretty">
              {property.building.note}
            </div>
          </div>

          <div className="bg-card border border-rule rounded-lg px-6 py-[22px] flex flex-col gap-[14px]">
            <SectionTitle>Съседство · радиус 200 м</SectionTitle>
            <div className="flex flex-col gap-[10px]">
              {property.nearby.map((nb) => (
                <div key={nb.label} className="flex flex-col gap-1">
                  <div className="flex justify-between text-sm">
                    <span className="text-ink-secondary">{nb.label}</span>
                    <span className="font-bold">{nb.val}</span>
                  </div>
                  <div className="h-[6px] rounded-[3px] bg-rule-soft overflow-hidden">
                    <div
                      className="h-full rounded-[3px] barfill"
                      style={{ width: nb.val, background: nb.color }}
                    />
                  </div>
                </div>
              ))}
            </div>
            <div className="text-data text-ink-muted">{property.nearbyNote}</div>
          </div>
        </section>

        {/* Section 4: Findings */}
        <section
          className="bg-card border border-rule rounded-lg px-6 py-[22px] flex flex-col gap-[10px] animate-fadeUp"
          style={{ animationDelay: "0.3s" }}
        >
          <SectionTitle className="mb-[6px]">Констатации</SectionTitle>
          {property.flags.map((fl, i) => (
            <div
              key={i}
              className="flex gap-3 items-start px-4 py-3 rounded-md"
              style={{ background: fl.bg }}
            >
              <span
                className="font-mono text-meta font-semibold flex-shrink-0 pt-[1px]"
                style={{ color: fl.color }}
              >
                {fl.tag}
              </span>
              <span className="text-[15px] text-ink text-pretty">
                {fl.text}
              </span>
            </div>
          ))}
        </section>

        <footer className="flex justify-between items-center pt-[10px] font-mono text-micro text-ink-faint flex-wrap gap-2">
          <span>
            Генерирано от cadastre-mcp · данни: КАИС OpenData (АГКК) ·
            демонстрация с примерни данни
          </span>
          <span>Не е правен съвет. Проверете при нотариус.</span>
        </footer>
      </main>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col">
      <span className="text-meta text-ink-muted uppercase tracking-[0.08em]">
        {label}
      </span>
      <span className="text-[20px] font-bold">{value}</span>
    </div>
  );
}

function BigStat({ value, label }: { value: string; label: string }) {
  return (
    <div className="flex flex-col gap-[2px]">
      <span className="text-[26px] font-extrabold">{value}</span>
      <span className="text-data text-ink-muted">{label}</span>
    </div>
  );
}

function SectionTitle({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <h2
      className={`m-0 font-display font-bold text-h2 ${className}`}
    >
      {children}
    </h2>
  );
}

function LegendChip({
  label,
  fill,
  border,
  borderWidth = 1,
}: {
  label: string;
  fill: string;
  border: string;
  borderWidth?: number;
}) {
  return (
    <span className="flex items-center gap-[6px]">
      <span
        className="w-[11px] h-[11px] rounded-[2px] inline-block"
        style={{ background: fill, border: `${borderWidth}px solid ${border}` }}
      />
      {label}
    </span>
  );
}
