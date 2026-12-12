export interface TerminalOutputEventRecord {
  execution_id: string;
  sequence: number;
  stream: "stdout" | "stderr" | "system";
  text_delta: string;
  occurred_at: string;
}
