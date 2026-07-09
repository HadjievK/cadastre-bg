"use client";

import { useEffect, useRef } from "react";
import type { Property } from "@/app/lib/types";
import { ANALYZING_STEPS, STEP_INTERVAL_MS } from "@/app/lib/scoring";

interface Props {
  property: Property;
  step: number;
  onAdvance: () => void;
  onComplete: () => void;
  showTools: boolean;
}

type StepState = "done" | "active" | "wait";

export function AnalyzingScreen({
  property,
  step,
  onAdvance,
  onComplete,
  showTools,
}: Props) {
  // Route the callbacks and current step through refs so the interval
  // effect can run once at mount instead of being torn down every tick.
  const stepRef = useRef(step);
  stepRef.current = step;
  const onAdvanceRef = useRef(onAdvance);
  onAdvanceRef.current = onAdvance;
  const onCompleteRef = useRef(onComplete);
  onCompleteRef.current = onComplete;

  useEffect(() => {
    const t = window.setInterval(() => {
      if (stepRef.current >= ANALYZING_STEPS.length - 1) {
        window.clearInterval(t);
        onCompleteRef.current();
      } else {
        onAdvanceRef.current();
      }
    }, STEP_INTERVAL_MS);
    return () => window.clearInterval(t);
  }, []);

  return (
    <div
      className="min-h-screen flex items-center justify-center p-6"
      style={{ background: "#201E1A", color: "#F6F3EC" }}
    >
      <div className="w-full max-w-[560px] flex flex-col gap-[30px]">
        <div className="flex flex-col gap-2">
          <span className="font-mono text-meta uppercase tracking-[0.12em] text-brand-rose">
            анализирам
          </span>
          <span className="font-mono text-[22px] font-semibold text-cream">
            {property.id}
          </span>
          <span className="text-[15px] text-ink-faint">{property.addr}</span>
        </div>

        <ol className="flex flex-col gap-[2px] list-none m-0 p-0">
          {ANALYZING_STEPS.map((s, i) => {
            const state: StepState =
              i < step ? "done" : i === step ? "active" : "wait";
            return (
              <li
                key={s.tool}
                className="flex items-center gap-[14px] px-[14px] py-[11px] rounded-[5px] transition-opacity"
                style={{
                  background: state === "active" ? "rgba(217,106,78,0.08)" : "transparent",
                  opacity: state === "wait" ? 0.45 : 1,
                }}
              >
                <div className="w-5 h-5 flex items-center justify-center flex-shrink-0">
                  {state === "active" && (
                    <div
                      className="rounded-full animate-spin-slow"
                      style={{
                        width: 14,
                        height: 14,
                        border: "2px solid rgba(246,243,236,0.25)",
                        borderTopColor: "#D96A4E",
                      }}
                    />
                  )}
                  {state === "done" && (
                    <span
                      className="text-sm font-bold"
                      style={{ color: "#7FA98F" }}
                      aria-label="стъпка завършена"
                    >
                      ✓
                    </span>
                  )}
                  {state === "wait" && (
                    <span className="text-sm" style={{ color: "#57534A" }}>
                      ·
                    </span>
                  )}
                </div>
                <div className="flex-1 flex flex-col gap-[1px]">
                  <span
                    className="text-[15px]"
                    style={{ color: state === "done" ? "#A79E8C" : "#F6F3EC" }}
                  >
                    {s.label}
                  </span>
                  {showTools && (
                    <span
                      className="font-mono text-micro"
                      style={{ color: "#6E6858" }}
                    >
                      {s.tool}
                    </span>
                  )}
                </div>
              </li>
            );
          })}
        </ol>

        <div
          className="font-mono text-micro flex justify-between"
          style={{ color: "#57534A" }}
        >
          <span>cadastre-mcp → DuckDB · София</span>
          <span className="animate-blink" aria-hidden>▊</span>
        </div>
      </div>
    </div>
  );
}
