"use client";

import { useState, useCallback } from "react";
import { Bot, ExternalLink, Layers } from "lucide-react";
import ResearchForm from "@/components/ResearchForm";
import AgentTimeline from "@/components/AgentTimeline";
import ReportViewer from "@/components/ReportViewer";
import SourcesPanel from "@/components/SourcesPanel";
import ExportButton from "@/components/ExportButton";
import { createResearchStream } from "@/lib/api";
import type { AgentEvent, ResearchMode } from "@/lib/types";

type AppState = "idle" | "streaming" | "complete" | "error";

export default function Home() {
  const [state, setState] = useState<AppState>("idle");
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [report, setReport] = useState<string>("");
  const [sources, setSources] = useState<string[]>([]);
  const [currentQuery, setCurrentQuery] = useState<string>("");
  const [errorMsg, setErrorMsg] = useState<string>("");

  const handleSubmit = useCallback((query: string, mode: ResearchMode) => {
    setEvents([]);
    setReport("");
    setSources([]);
    setErrorMsg("");
    setCurrentQuery(query);
    setState("streaming");

    createResearchStream(
      query,
      mode,
      (event) => {
        if (event.type === "report_ready") {
          setReport(event.report ?? "");
          setSources(event.sources ?? []);
        } else {
          setEvents((prev) => [...prev, event]);
        }
      },
      () => setState((prev) => (prev === "streaming" ? "complete" : prev)),
      (msg) => {
        setErrorMsg(msg);
        setState("error");
      }
    );
  }, []);

  const hasReport = report.length > 0;
  const isStreaming = state === "streaming";

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-zinc-800 no-print">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-white">ResearchCrew</h1>
              <p className="text-xs text-zinc-500">Multi-Agent Research Intelligence</p>
            </div>
          </div>
          <div className="flex items-center gap-4 text-xs text-zinc-500">
            <span className="flex items-center gap-1.5">
              <Layers className="w-3.5 h-3.5" />
              CrewAI · FastAPI · Next.js
            </span>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 hover:text-zinc-300 transition-colors"
            >
              <ExternalLink className="w-3.5 h-3.5" />
              GitHub
            </a>
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 py-8">
        <div className="mb-8 no-print">
          {state === "idle" && (
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-white mb-3">
                AI-Powered Research Intelligence
              </h2>
              <p className="text-zinc-400 max-w-xl mx-auto">
                Four specialized AI agents collaborate to research any company or market —
                searching the web, analyzing financials, mapping competitors, and delivering
                a professional intelligence report in real-time.
              </p>
            </div>
          )}
          <div className={state === "idle" ? "max-w-2xl mx-auto" : ""}>
            <ResearchForm onSubmit={handleSubmit} isStreaming={isStreaming} />
          </div>
        </div>

        {state === "error" && (
          <div className="rounded-xl border border-red-900 bg-red-950/30 p-4 mb-6">
            <p className="text-sm text-red-400">
              <span className="font-medium">Error: </span>
              {errorMsg}
            </p>
          </div>
        )}

        {(events.length > 0 || hasReport) && (
          <div
            className={`gap-6 ${
              hasReport
                ? "grid grid-cols-1 lg:grid-cols-[1fr_2fr]"
                : "flex flex-col max-w-2xl mx-auto"
            }`}
          >
            <div className="space-y-4 no-print">
              {events.length > 0 && (
                <AgentTimeline events={events} isStreaming={isStreaming} />
              )}
              {hasReport && sources.length > 0 && (
                <SourcesPanel sources={sources} />
              )}
            </div>

            {hasReport && (
              <div className="space-y-4">
                <div className="flex items-center justify-between no-print">
                  <h3 className="text-sm font-medium text-zinc-400">
                    Research complete for{" "}
                    <span className="text-white">&ldquo;{currentQuery}&rdquo;</span>
                  </h3>
                  <ExportButton report={report} query={currentQuery} />
                </div>
                <ReportViewer report={report} />
              </div>
            )}
          </div>
        )}

        {state === "idle" && (
          <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-4 max-w-3xl mx-auto">
            {[
              {
                title: "4 Specialized Agents",
                desc: "Research Analyst, Financial Specialist, Market Expert, and Content Director collaborate sequentially via CrewAI.",
                color: "border-blue-900 bg-blue-950/20",
              },
              {
                title: "Live Web Search",
                desc: "Agents use Tavily Search, Wikipedia, and Yahoo Finance for real-time, cited data.",
                color: "border-purple-900 bg-purple-950/20",
              },
              {
                title: "Professional Reports",
                desc: "Executive Summary, Financial Snapshot, Competitive Landscape, and sourced citations.",
                color: "border-emerald-900 bg-emerald-950/20",
              },
            ].map((f) => (
              <div key={f.title} className={`rounded-xl border p-4 ${f.color}`}>
                <h3 className="text-sm font-semibold text-white mb-1">{f.title}</h3>
                <p className="text-xs text-zinc-500 leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        )}
      </main>

      <footer className="border-t border-zinc-800 py-4 no-print">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 text-center text-xs text-zinc-600">
          ResearchCrew — Multi-Agent Research Intelligence · CrewAI · FastAPI · Next.js
        </div>
      </footer>
    </div>
  );
}
