import Dashboard from "@/components/Dashboard";
export default async function CasePage({params}:{params:Promise<{id:string}>}){const{id}=await params;return <Dashboard caseId={id}/>}
