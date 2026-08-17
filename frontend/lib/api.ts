import { Analysis, Case, Document, Evidence, GraphData, Recommendation } from "./types";

export const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
async function request<T>(path:string, init?:RequestInit):Promise<T> {
  const response = await fetch(`${API}${path}`, {...init, cache:"no-store"});
  if (!response.ok) { const body = await response.json().catch(()=>({})); throw new Error(body.detail || "AtlasProof is temporarily unavailable."); }
  return response.json();
}
export const api = {
  launchDemo: ()=>request<Case>("/api/demo", {method:"POST"}),
  case: (id:string)=>request<Case>(`/api/cases/${id}`),
  analysis: (id:string)=>request<Analysis>(`/api/cases/${id}/analysis/latest`),
  documents: (id:string)=>request<Document[]>(`/api/cases/${id}/documents`),
  evidence: (id:string)=>request<Evidence[]>(`/api/cases/${id}/evidence`),
  recommendations: (id:string)=>request<Recommendation[]>(`/api/cases/${id}/recommendations`),
  graph: (id:string)=>request<GraphData>(`/api/cases/${id}/graph`),
  addCompletion: (id:string)=>request<Document>(`/api/cases/${id}/demo-completion`, {method:"POST"}),
  analyze: (id:string)=>request(`/api/cases/${id}/analyze`, {method:"POST"}),
  createCase: (name:string, profession:string)=>request<Case>("/api/cases", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name,profession})}),
  upload: async (id:string, file:File)=>{ const body=new FormData();body.append("file",file);return request<Document>(`/api/cases/${id}/documents`,{method:"POST",body}); },
};

