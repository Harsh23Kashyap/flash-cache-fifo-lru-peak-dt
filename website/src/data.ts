// Loads data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; display_values: string[] }
export interface TraceRow { trace: string; lru: string; fifo: string; d: string; write_gap: string; status: "at target" | "below floor" | "confound"; claim_ids: string[] }
export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  traces: TraceRow[];
  summary: { verdict: string; traces_at_target: number; n_traces: number; target_points: string; saved_trace: string };
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.traces) || data.traces.length === 0 || !data.summary) {
    throw new Error("unexpected data shape");
  }
  return data;
}
