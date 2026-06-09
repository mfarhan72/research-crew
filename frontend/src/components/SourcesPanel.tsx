"use client";

import { ExternalLink } from "lucide-react";

interface Props {
  sources: string[];
}

function Source({ url, index }: { url: string; index: number }) {
  let hostname = url;
  try {
    hostname = new URL(url).hostname.replace(/^www\./, "");
  } catch {
    /* keep raw */
  }

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="flex items-start gap-3 p-3 rounded-lg bg-zinc-900 hover:bg-zinc-800 transition-colors group"
    >
      <span className="text-xs text-zinc-600 font-mono mt-0.5 shrink-0 w-5 text-right">
        {index + 1}.
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-xs text-blue-400 truncate group-hover:underline">{hostname}</p>
        <p className="text-xs text-zinc-600 truncate mt-0.5">{url}</p>
      </div>
      <ExternalLink className="w-3 h-3 text-zinc-700 group-hover:text-zinc-400 shrink-0 mt-0.5 transition-colors" />
    </a>
  );
}

export default function SourcesPanel({ sources }: Props) {
  if (sources.length === 0) return null;

  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-950 overflow-hidden">
      <div className="px-4 py-3 border-b border-zinc-800 bg-zinc-900">
        <span className="text-sm font-medium text-zinc-300">
          Sources
          <span className="ml-2 text-xs text-zinc-600 font-normal">({sources.length})</span>
        </span>
      </div>
      <div className="p-3 space-y-1.5 max-h-60 overflow-y-auto">
        {sources.map((url, i) => (
          <Source key={i} url={url} index={i} />
        ))}
      </div>
    </div>
  );
}
