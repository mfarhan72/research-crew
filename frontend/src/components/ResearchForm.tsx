"use client";

import { useState } from "react";
import { Search, Building2, TrendingUp } from "lucide-react";
import type { ResearchMode } from "@/lib/types";

interface Props {
  onSubmit: (query: string, mode: ResearchMode) => void;
  isStreaming: boolean;
}

export default function ResearchForm({ onSubmit, isStreaming }: Props) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<ResearchMode>("company");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim().length < 2 || isStreaming) return;
    onSubmit(query.trim(), mode);
  };

  const examples =
    mode === "company"
      ? ["Apple Inc", "OpenAI", "Nvidia", "SpaceX"]
      : ["Electric Vehicle market", "Generative AI industry", "Cloud Computing"];

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className="flex gap-3 mb-4">
        <button
          type="button"
          onClick={() => setMode("company")}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all border ${
            mode === "company"
              ? "bg-blue-600 border-blue-600 text-white"
              : "bg-transparent border-zinc-700 text-zinc-400 hover:border-zinc-500"
          }`}
        >
          <Building2 className="w-4 h-4" />
          Company Research
        </button>
        <button
          type="button"
          onClick={() => setMode("market")}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all border ${
            mode === "market"
              ? "bg-purple-600 border-purple-600 text-white"
              : "bg-transparent border-zinc-700 text-zinc-400 hover:border-zinc-500"
          }`}
        >
          <TrendingUp className="w-4 h-4" />
          Market Analysis
        </button>
      </div>

      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-zinc-500" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={
              mode === "company"
                ? "Enter company name (e.g. Apple Inc)"
                : "Enter market topic (e.g. Electric Vehicle market)"
            }
            className="w-full pl-10 pr-4 py-3 bg-zinc-900 border border-zinc-700 rounded-lg text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all"
            disabled={isStreaming}
          />
        </div>
        <button
          type="submit"
          disabled={query.trim().length < 2 || isStreaming}
          className="px-6 py-3 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-all"
        >
          {isStreaming ? "Researching…" : "Research"}
        </button>
      </div>

      <div className="flex gap-2 mt-3 flex-wrap">
        <span className="text-xs text-zinc-600">Try:</span>
        {examples.map((ex) => (
          <button
            key={ex}
            type="button"
            onClick={() => setQuery(ex)}
            disabled={isStreaming}
            className="text-xs text-zinc-500 hover:text-zinc-300 transition-colors disabled:opacity-40"
          >
            {ex}
          </button>
        ))}
      </div>
    </form>
  );
}
