import React from "react";
import Head from "next/head";
import { Navbar } from "./Navbar";
import { Sidebar } from "./Sidebar";
import { ResearchDisclaimer } from "./ResearchDisclaimer";

interface Props {
  children: React.ReactNode;
  title?: string;
  showSidebar?: boolean;
}

export const Layout: React.FC<Props> = ({
  children,
  title = "Memory Illusion Lab — Cognitive Psychology & Deep Learning",
  showSidebar = false,
}) => {
  return (
    <>
      <Head>
        <title>{title}</title>
        <meta
          name="description"
          content="A Deep Learning-Based Research Platform for Analysing and Predicting Human Memory Distortion through the DRM Paradigm."
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="min-h-screen flex flex-col bg-slate-50/50 text-slate-900 selection:bg-indigo-100 selection:text-indigo-900">
        <ResearchDisclaimer variant="banner" />
        <Navbar />

        <div className="flex-1 flex max-w-7xl w-full mx-auto">
          {showSidebar && <Sidebar />}
          <main className="flex-1 px-4 sm:px-6 lg:px-8 py-8 min-w-0">
            {children}
          </main>
        </div>

        <footer className="border-t border-slate-200 bg-white py-6 mt-12 text-xs text-slate-600">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-800">Memory Illusion Lab</span>
              <span>•</span>
              <span>Cognitive Psychology Course Project</span>
            </div>
            <div className="flex items-center gap-4 text-slate-600">
              <span>Dataset: OSF DRM False Memory Study (Mak, 2024)</span>
              <span>•</span>
              <span>DOI: 10.5334/jopd.98</span>
            </div>
          </div>
        </footer>
      </div>
    </>
  );
};
