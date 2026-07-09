"use client";

import { useState } from "react";
import { SearchScreen } from "./components/SearchScreen";
import { AnalyzingScreen } from "./components/AnalyzingScreen";
import { ReportScreen } from "./components/ReportScreen";
import { WaitlistDialog } from "./components/WaitlistDialog";
import { MOCK_PROPERTIES } from "./lib/mock-data";
import type { Mode, Screen } from "./lib/types";

/**
 * The whole prototype lives inside one client component because the state
 * is trivially small (screen, query, selection, step) and everything is
 * mock data — no server fetching. When the real backend arrives, the
 * ReportScreen becomes a server component with `params` and this file
 * shrinks to just the search + analyzing flow.
 */
export default function Home() {
  const [screen, setScreen] = useState<Screen>("search");
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [step, setStep] = useState(0);
  const [waitlistOpen, setWaitlistOpen] = useState(false);

  // Broker mode is currently a compile-time preference. Later this will
  // become a real toggle wired to auth (brokers sign up to a paid tier).
  const mode: Mode = "buyer";
  const showTools = true;

  const property =
    MOCK_PROPERTIES.find((p) => p.id === selectedId) ?? MOCK_PROPERTIES[0];

  const startAnalysis = (id: string) => {
    setSelectedId(id);
    setStep(0);
    setScreen("analyzing");
  };

  const goHome = () => {
    setScreen("search");
    setQuery("");
  };

  return (
    <>
      {screen === "search" && (
        <SearchScreen
          properties={MOCK_PROPERTIES}
          query={query}
          onQueryChange={setQuery}
          onSelect={startAnalysis}
          onOpenWaitlist={() => setWaitlistOpen(true)}
          mode={mode}
        />
      )}
      {screen === "analyzing" && (
        <AnalyzingScreen
          property={property}
          step={step}
          onAdvance={() => setStep((s) => s + 1)}
          onComplete={() => setScreen("report")}
          showTools={showTools}
        />
      )}
      {screen === "report" && (
        <ReportScreen
          property={property}
          mode={mode}
          onBack={goHome}
        />
      )}

      <WaitlistDialog
        open={waitlistOpen}
        onClose={() => setWaitlistOpen(false)}
      />
    </>
  );
}
