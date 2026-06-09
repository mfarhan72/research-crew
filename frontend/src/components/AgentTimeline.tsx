"use client";

import { useEffect, useRef } from "react";
import { Bot, Search, CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import type { AgentEvent } from "@/lib/types";

interface Props {
  events: AgentEvent[];
  isStreaming: boolean;
}

const AGENT_COLORS: Record<string, string> = {
  "Senior Research Analyst": "text-blue-400",
  "Financial Intelligence Specialist": "text-emerald-400",
  "Market Intelligence Expert": "text-purple-400",
  "Content Director": "text-amber-400",
  "Market Research Specialist": "text-cyan-400",
  "Competitive Intelligence Analyst": "text-pink-400",
  "Strategic Market Analyst": "text-orange-400",
  "Quality Assurance Analyst": "text-rose-400",
};

const AGENT_BG: Record<string, string> = {
  "Senior Research Analyst": "bg-blue-500/10 border-blue-500/30",
  "Financial Intelligence Specialist": "bg-emerald-500/10 border-emerald-500/30",
  "Market Intelligence Expert": "bg-purple-500/10 border-purple-500/30",
  "Content Director": "bg-amber-500/10 border-amber-500/30",
  "Market Research Specialist": "bg-cyan-500/10 border-cyan-500/30",
  "Competitive Intelligence Analyst": "bg-pink-500/10 border-pink-500/30",
  "Strategic Market Analyst": "bg-orange-500/10 border-orange-500/30",
};

function EventRow({ event }: { event: AgentEvent }) {
  if (event.type === "research_start") {
    return (
      <div className="flex items-center gap-2 py-2 border-b border-zinc-800">
        <Loader2 className="w-4 h-4 text-blue-400 animate-spin shrink-0" />
        <span className="text-sm text-zinc-300">
          Starting research for <span className="text-white font-medium">&ldquo;{event.query}&rdquo;</span>
          <span className="ml-2 text-xs px-2 py-0.5 rounded-full bg-zinc-800 text-zinc-400 capitalize">
            {event.mode}
          </span>
        </span>
      </div>
    );
  }

  if (event.type === "tool_use") {
    return (
      <div className="flex items-start gap-2 py-2">
        <Search className="w-4 h-4 text-zinc-500 mt-0.5 shrink-0" />
        <div className="min-w-0">
          <span className="text-xs font-mono text-zinc-500">{event.tool}</span>
          {event.input && (
            <p className="text-xs text-zinc-600 truncate mt-0.5">{event.input}</p>
          )}
        </div>
      </div>
    );
  }

  if (event.type === "agent_output") {
    const agentName = event.agent;
    const colorClass = agentName ? AGENT_COLORS[agentName] ?? "text-zinc-300" : "text-zinc-300";
    const bgClass = agentName ? AGENT_BG[agentName] ?? "bg-zinc-800 border-zinc-700" : "bg-zinc-800 border-zinc-700";
    return (
      <div className={`flex items-start gap-2 py-2 px-3 rounded-lg border ${bgClass} my-1`}>
        <Bot className={`w-4 h-4 mt-0.5 shrink-0 ${colorClass}`} />
        <div className="min-w-0">
          {agentName && (
            <p className={`text-xs font-semibold mb-1 ${colorClass}`}>{agentName}</p>
          )}
          <p className="text-xs text-zinc-400 leading-relaxed line-clamp-4">
            {event.content}
          </p>
        </div>
      </div>
    );
  }

  if (event.type === "task_complete") {
    return (
      <div className="flex items-center gap-2 py-2">
        <CheckCircle className="w-4 h-4 text-emerald-500 shrink-0" />
        <span className="text-xs text-emerald-500 font-medium">Task complete</span>
      </div>
    );
  }

  if (event.type === "error") {
    return (
      <div className="flex items-center gap-2 py-2">
        <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
        <span className="text-xs text-red-400">{event.message}</span>
      </div>
    );
  }

  return null;
}

export default function AgentTimeline({ events, isStreaming }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events.length]);

  const visibleEvents = events.filter(
    (e) => !["heartbeat", "done", "report_ready"].includes(e.type)
  );

  if (visibleEvents.length === 0 && !isStreaming) return null;

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-950 overflow-hidden">
      <div className="flex items-center gap-2 px-4 py-3 border-b border-zinc-800 bg-zinc-900">
        <div className="flex gap-1.5">
          <span className="w-3 h-3 rounded-full bg-red-500/60" />
          <span className="w-3 h-3 rounded-full bg-yellow-500/60" />
          <span className="w-3 h-3 rounded-full bg-emerald-500/60" />
        </div>
        <span className="text-xs text-zinc-500 ml-2 font-mono">agent activity stream</span>
        {isStreaming && (
          <span className="ml-auto flex items-center gap-1.5 text-xs text-blue-400">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse" />
            Live
          </span>
        )}
      </div>
      <div className="p-4 max-h-80 overflow-y-auto space-y-0.5 font-mono text-xs">
        {visibleEvents.map((event, i) => (
          <EventRow key={i} event={event} />
        ))}
        {isStreaming && (
          <div className="flex items-center gap-2 py-2">
            <Loader2 className="w-3 h-3 text-zinc-600 animate-spin" />
            <span className="text-zinc-700">processing…</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
