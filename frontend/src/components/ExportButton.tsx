"use client";

import { Download, Printer } from "lucide-react";

interface Props {
  report: string;
  query: string;
}

export default function ExportButton({ report, query }: Props) {
  const downloadMarkdown = () => {
    const blob = new Blob([report], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `research-${query.toLowerCase().replace(/\s+/g, "-")}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const printReport = () => {
    window.print();
  };

  return (
    <div className="flex gap-2">
      <button
        onClick={downloadMarkdown}
        className="flex items-center gap-2 px-3 py-2 text-xs font-medium text-zinc-400 hover:text-white border border-zinc-700 hover:border-zinc-500 rounded-lg transition-all"
      >
        <Download className="w-3.5 h-3.5" />
        Download .md
      </button>
      <button
        onClick={printReport}
        className="flex items-center gap-2 px-3 py-2 text-xs font-medium text-zinc-400 hover:text-white border border-zinc-700 hover:border-zinc-500 rounded-lg transition-all"
      >
        <Printer className="w-3.5 h-3.5" />
        Export PDF
      </button>
    </div>
  );
}
