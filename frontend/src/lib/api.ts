import type { AgentEvent, ResearchMode, ResearchResult } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function createResearchStream(
  query: string,
  mode: ResearchMode,
  onEvent: (event: AgentEvent) => void,
  onDone: () => void,
  onError: (message: string) => void
): () => void {
  const url = `${API_BASE}/api/research/stream?query=${encodeURIComponent(query)}&mode=${mode}`;
  const es = new EventSource(url);

  es.onmessage = (e) => {
    try {
      const event: AgentEvent = JSON.parse(e.data);
      onEvent(event);
      if (event.type === "done" || event.type === "error") {
        if (event.type === "error") onError(event.message ?? "Unknown error");
        es.close();
        onDone();
      }
    } catch {
      // ignore malformed frames
    }
  };

  es.onerror = () => {
    es.close();
    onError("Connection lost. The server may still be processing.");
    onDone();
  };

  return () => es.close();
}

export async function fetchHistory(): Promise<ResearchResult[]> {
  const res = await fetch(`${API_BASE}/api/research/history`);
  if (!res.ok) throw new Error("Failed to fetch history");
  return res.json();
}
