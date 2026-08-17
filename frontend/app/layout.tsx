import type { Metadata } from "next";
import { Inter, Manrope } from "next/font/google";
import "./globals.css";

const inter=Inter({subsets:["latin"],variable:"--font-inter"});
const manrope=Manrope({subsets:["latin"],variable:"--font-manrope"});
export const metadata:Metadata={title:"AtlasProof — Evidence Intelligence",description:"Turn scattered achievements into an evidence-backed immigration strategy."};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en" data-scroll-behavior="smooth"><body className={`${inter.variable} ${manrope.variable}`}>{children}</body></html>}
