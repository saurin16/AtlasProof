export type Case = { id: string; name: string; profession: string; pathway: string; is_demo: boolean };
export type Document = { id: string; filename: string; mime_type: string; status: string; evidence_count: number };
export type AgentEvent = { agent: string; status: "complete" | "warning" | "running" | "error"; message: string; duration_ms: number };
export type Analysis = { run_id: string; status: string; score: number; previous_score: number | null; score_change: number; evidence_count: number; criteria_supported: number; critical_gaps: number; contradictions: number; events: AgentEvent[]; breakdown: {value:number;label:string;kind:string}[]; category_scores: Record<string,number>; provider: string };
export type Evidence = { id:string;title:string;type:string;organization:string;date:string;description:string;source_excerpt:string;source:string;confidence:number;mapping:{criterion:string;fit:string;reason:string;missing_support:string[]}|null;challenge:{severity:string;challenge:string;missing_evidence:string[];resolved:boolean}|null };
export type Recommendation = { id:string;title:string;reason:string;impact:string;effort:string;related_criterion:string;suggested_documents:string[];status:string };
export type GraphData = { nodes: {id:string;type:string;label:string;subtitle:string;data?:Record<string,unknown>}[]; edges:{source:string;target:string}[] };

