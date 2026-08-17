"use client";
import React from "react";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ArrowRight, BrainCircuit, FileSearch, GitFork, ShieldCheck } from "lucide-react";
import { api } from "@/lib/api";

export default function Landing(){
 const router=useRouter();const [loading,setLoading]=useState(false);const [error,setError]=useState("");
 async function demo(){setLoading(true);setError("");try{const c=await api.launchDemo();router.push(`/case/${c.id}?demo=true`)}catch(e){setError(e instanceof Error?e.message:"Could not launch demo");setLoading(false)}}
 return <main className="min-h-screen overflow-hidden bg-[#061017] grid-bg">
  <div className="pointer-events-none absolute left-1/2 top-[-25rem] h-[52rem] w-[52rem] -translate-x-1/2 rounded-full bg-teal-400/[.08] blur-3xl" />
  <nav className="relative mx-auto flex max-w-7xl items-center justify-between px-6 py-7 lg:px-10"><div className="flex items-center gap-3"><div className="grid h-9 w-9 place-items-center rounded-xl border border-teal-300/30 bg-teal-300/10"><GitFork size={18} className="text-teal-300"/></div><span className="font-display text-lg font-bold tracking-tight">AtlasProof</span></div><span className="hidden text-xs text-slate-400 sm:block">O-1A Evidence Intelligence</span></nav>
  <section className="relative mx-auto max-w-7xl px-6 pb-24 pt-20 text-center lg:px-10 lg:pt-28">
   <motion.div initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{duration:.65}}><div className="mx-auto mb-7 inline-flex items-center gap-2 rounded-full border border-teal-300/20 bg-teal-300/[.06] px-4 py-2 text-xs text-teal-200"><span className="h-1.5 w-1.5 rounded-full bg-teal-300 shadow-[0_0_12px_#5eead4]"/>Five specialized agents. One explainable case.</div>
   <h1 className="text-balance font-display text-5xl font-semibold leading-[1.02] tracking-[-.045em] text-white sm:text-7xl lg:text-[5.4rem]">Your achievements deserve<br/><span className="bg-gradient-to-r from-teal-200 via-cyan-200 to-sky-300 bg-clip-text text-transparent">evidence that holds up.</span></h1>
   <p className="mx-auto mt-7 max-w-2xl text-balance text-base leading-7 text-slate-400 sm:text-lg">AI agents organize your professional evidence, map it against O-1A categories, challenge weak claims, detect contradictions, and show what to strengthen next.</p>
   <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row"><button onClick={demo} disabled={loading} className="group flex min-w-48 items-center justify-center gap-2 rounded-xl bg-teal-300 px-6 py-3.5 text-sm font-bold text-slate-950 transition hover:bg-teal-200 disabled:opacity-60">{loading?"Preparing case…":"Try Demo Case"}<ArrowRight size={16} className="transition group-hover:translate-x-1"/></button><a href="/new" className="flex min-w-48 items-center justify-center rounded-xl border border-white/10 bg-white/[.035] px-6 py-3.5 text-sm font-semibold text-slate-200 transition hover:bg-white/[.07]">Analyze My Evidence</a></div>{error&&<p role="alert" className="mt-4 text-sm text-rose-300">{error} Is the API running on port 8000?</p>}</motion.div>
   <motion.div initial={{opacity:0,y:30}} animate={{opacity:1,y:0}} transition={{delay:.25,duration:.7}} className="glass mx-auto mt-20 grid max-w-5xl overflow-hidden rounded-2xl text-left sm:grid-cols-3">
    {[{i:FileSearch,t:"Trace every claim",d:"Evidence stays linked to its source document and exact excerpt."},{i:BrainCircuit,t:"Challenge the weak spots",d:"A skeptical agent separates invitations from proof of completed activity."},{i:GitFork,t:"See the whole case",d:"An interactive graph connects sources, evidence, criteria, gaps, and actions."}].map((x,n)=><div key={x.t} className={`p-7 ${n?"border-t border-white/[.07] sm:border-l sm:border-t-0":""}`}><x.i className="mb-5 text-teal-300" size={21}/><h2 className="font-display text-base font-bold text-white">{x.t}</h2><p className="mt-2 text-sm leading-6 text-slate-400">{x.d}</p></div>)}
   </motion.div>
  </section>
  <footer className="relative border-t border-white/[.06] px-6 py-6"><div className="mx-auto flex max-w-7xl items-start gap-3 text-xs leading-5 text-slate-500"><ShieldCheck size={16} className="mt-0.5 shrink-0 text-slate-400"/><p>AtlasProof organizes and evaluates evidence for informational purposes. It does not provide legal advice or predict immigration outcomes.</p></div></footer>
 </main>
}
