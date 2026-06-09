export type ResearchMode = "company" | "market";

export interface AgentEvent {
  type:
    | "research_start"
    | "tool_use"
    | "agent_output"
    | "task_complete"
    | "report_ready"
    | "heartbeat"
    | "done"
    | "error";
  id?: string;
  query?: string;
  mode?: string;
  agent?: string;
  tool?: string;
  input?: string;
  content?: string;
  report?: string;
  sources?: string[];
  message?: string;
}

export interface ResearchResult {
  id: string;
  query: string;
  mode: string;
  report: string;
  sources: string[];
  created_at: string;
}
