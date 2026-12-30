import React from "react";
import Link from "next/link";
import {
  Brain,
  Sparkles,
  ArrowRight,
  BookOpen,
  BrainCircuit,
  Eye,
  Clock,
  Layers,
  Lightbulb,
  ShieldCheck,
  CheckCircle2,
  HelpCircle,
  FlaskConical,
} from "lucide-react";
import { Layout } from "../components/Layout";
import { ResearchDisclaimer } from "../components/ResearchDisclaimer";

export default function LandingPage() {
  const experiments = [
    {
      id: "word-association",
      title: "False Memory Test",
      tagline: "Can you remember a word that was never shown?",
      description:
        "Study a list of closely related words. When asked to recall them, will your brain invent the missing central concept that ties them all together?",
      icon: BrainCircuit,
      href: "/experiments/word-association",
      time: "3 mins",
      badge: "Deese–Roediger–McDermott Paradigm",
      color: "from-indigo-900 to-slate-900",
    },
    {
      id: "visual-memory",
      title: "Visual Memory Test",
      tagline: "Can you distinguish familiar images from new ones?",
      description:
        "Examine a gallery of real pictorial objects, then test your ability to distinguish items you actually saw from new distractor foils using Signal Detection (d').",
      icon: Eye,
      href: "/experiments/visual-memory",
      time: "2 mins",
      badge: "Real Images & Signal Detection",
      color: "from-teal-900 to-slate-900",
    },
    {
      id: "memory-delay",
      title: "Spatial Memory & Retention",
      tagline: "Can you reconstruct object locations on a grid?",
      description:
        "Study 8 objects arranged on a 4 × 4 grid, solve a 15-second distractor arithmetic challenge, and reconstruct the spatial coordinates from memory.",
      icon: Clock,
      href: "/experiments/memory-delay",
      time: "2 mins",
      badge: "4 × 4 Spatial Reconstruction",
      color: "from-purple-900 to-slate-900",
    },
  ];

  return (
    <Layout>
      <div className="space-y-24 py-8 sm:py-12">
        {/* HERO SECTION */}
        <section className="bg-midnightNavy text-white py-20 px-4 md:px-12 lg:px-24">
          <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center gap-12">
            {/* Text Content */}
            <div className="flex-1 space-y-6">
              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight">
                YOUR MEMORY IS NOT WHAT YOU THINK.
              </h1>
              <p className="text-lg md:text-xl text-midnightNavy/80 max-w-lg">
                Explore how your brain remembers, forgets and sometimes creates memories that never happened.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 mt-4">
                <Link
                  href="/experiments/word-association"
                  className="inline-flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-electricLavender text-midnightNavy font-semibold hover:bg-electricLavender/80 transition-colors"
                >
                  ENTER THE MEMORY LAB
                </Link>
                <Link
                  href="/insights"
                  className="inline-flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-deepIndigo text-white font-semibold hover:bg-deepIndigo/80 transition-colors"
                >
                  DISCOVER THE SCIENCE
                </Link>
              </div>
            </div>
            {/* Illustration */}
            <div className="flex-1 hidden md:block">
              <img src="/hero/brain-network.svg" alt="Abstract neural network illustration" className="w-full h-auto animate-fadeIn" />
            </div>
          </div>
        </section>

        {/* INTRODUCTION: RECONSTRUCTIVE MEMORY */}
        <section className="max-w-4xl mx-auto bg-white border border-slate-200/90 rounded-3xl p-8 sm:p-10 shadow-sm space-y-6">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-700 shrink-0">
              <Brain className="w-6 h-6" />
            </div>
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                Cognitive Principle
              </span>
              <h2 className="text-xl sm:text-2xl font-bold text-slate-900">
                Memory Is an Active Reconstruction, Not a Video Recording
              </h2>
            </div>
          </div>

          <div className="text-sm text-slate-600 leading-relaxed space-y-3 pt-1">
            <p>
              Most of us believe that our memory works like a camcorder—faithfully recording past events and playing them back when needed. In reality, cognitive psychology has proven that <strong><em>memory is reconstructive</em></strong>.
            </p>
            <p>
              Every time you recall an event or a list of words, your brain pieces together fragments of stored details with current context, general knowledge, and associative connections. In doing so, the brain often fills in missing information with what <em>makes sense</em>, creating vivid, highly confident memories of things that were never actually presented.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4 border-t border-slate-100 text-xs">
            <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100 space-y-1">
              <div className="font-bold text-slate-900">Correct Recall</div>
              <p className="text-slate-500">Remembering information that was actually presented in the study list.</p>
            </div>
            <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-100 space-y-1">
              <div className="font-bold text-slate-900">Forgetting & Decay</div>
              <p className="text-slate-500">Omitting presented information over time due to interference and decay.</p>
            </div>
            <div className="p-3.5 bg-indigo-50/60 rounded-2xl border border-indigo-100 space-y-1">
              <div className="font-bold text-indigo-950">False Memory</div>
              <p className="text-indigo-700/80">Recalling strongly associated information that was never shown.</p>
            </div>
          </div>
        </section>

        {/* THREE PROMINENT EXPERIMENT CARDS */}
        <section id="experiments" className="max-w-5xl mx-auto space-y-8 scroll-mt-24">
          <div className="text-center space-y-2">
            <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
              Interactive Cognitive Experiments
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
              Experience the Memory Illusion
            </h2>
            <p className="text-sm text-slate-500 max-w-xl mx-auto">
              Test your own memory through three classic cognitive psychology protocols. Each test takes under 3 minutes.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {experiments.map((exp) => {
              const Icon = exp.icon;
              return (
                <div
                  key={exp.id}
                  className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-7 shadow-sm hover:shadow-md hover:border-slate-300 transition-all flex flex-col justify-between group"
                >
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="w-12 h-12 rounded-2xl bg-slate-900 flex items-center justify-center text-white shadow-sm group-hover:scale-105 transition-transform">
                        <Icon className="w-6 h-6 text-accent-400" />
                      </div>
                      <span className="text-[10px] font-bold px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 border border-slate-200">
                        {exp.time}
                      </span>
                    </div>

                    <div className="space-y-1.5">
                      <span className="text-[11px] font-bold text-accent-700 uppercase tracking-wide">
                        {exp.badge}
                      </span>
                      <h3 className="text-xl font-bold text-slate-900 group-hover:text-indigo-950 transition-colors">
                        {exp.title}
                      </h3>
                      <p className="text-xs font-semibold text-indigo-900">
                        "{exp.tagline}"
                      </p>
                      <p className="text-xs text-slate-600 leading-relaxed pt-1">
                        {exp.description}
                      </p>
                    </div>
                  </div>

                  <div className="pt-6 mt-4 border-t border-slate-100">
                    <Link
                      href={exp.href}
                      className="w-full inline-flex items-center justify-center gap-2 py-3 px-4 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-all shadow-sm"
                    >
                      <span>Start Experiment</span>
                      <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* SECTION: THE SCIENCE BEHIND MEMORY */}
        <section className="max-w-5xl mx-auto space-y-8">
          <div className="text-center space-y-2">
            <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
              Educational Foundations
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
              The Science Behind Memory
            </h2>
            <p className="text-sm text-slate-500 max-w-xl mx-auto">
              Simple explanations of foundational discoveries from cognitive psychology.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-3">
              <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-700">
                <Layers className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-slate-900 text-base">Spreading Activation</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Concepts in your mind are stored as an interconnected web. When you see <em>bed, awake, tired, dream</em>, mental energy spreads across links toward the concept <em>sleep</em>, making it feel just as vivid as words you physically saw.
              </p>
            </div>

            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-3">
              <div className="w-10 h-10 rounded-xl bg-amber-50 border border-amber-100 flex items-center justify-center text-amber-700">
                <HelpCircle className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-slate-900 text-base">Why We Confidently Misremember</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Confidence does not equal accuracy. When an idea comes to mind easily (cognitive fluency), the brain mistakes that mental ease for genuine past experience—a phenomenon known as a source-monitoring error.
              </p>
            </div>

            <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-3">
              <div className="w-10 h-10 rounded-xl bg-teal-50 border border-teal-100 flex items-center justify-center text-teal-700">
                <Clock className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-slate-900 text-base">Gist vs. Verbatim Decay</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                According to Fuzzy-Trace Theory, we store exact sensory details ("verbatim traces") alongside general meaning ("gist traces"). Verbatim details fade quickly, while gist persists—leaving us vulnerable to semantic false memories over time.
              </p>
            </div>
          </div>

          <div className="text-center pt-2">
            <Link
              href="/insights"
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-900 hover:text-indigo-950 underline underline-offset-4"
            >
              <span>Explore all Memory Lab Insights & FAQs</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </section>

        {/* RESEARCH CONNECTION CALLOUT */}
        <section className="max-w-4xl mx-auto bg-slate-900 text-white rounded-3xl p-8 sm:p-10 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-accent-300 uppercase tracking-wider">
              <Sparkles className="w-3.5 h-3.5" />
              Real Scientific Data
            </div>
            <h3 className="text-xl sm:text-2xl font-bold">
              Powered by Empirical Human Memory Studies
            </h3>
            <p className="text-xs text-slate-300 max-w-xl leading-relaxed">
              Our experiments and deep learning benchmarks are derived from a landmark 488-participant study published on the Open Science Framework (DOI: 10.5334/jopd.98).
            </p>
          </div>
          <Link
            href="/research"
            className="shrink-0 inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-white text-slate-900 font-semibold text-xs hover:bg-slate-100 transition-colors shadow-sm"
          >
            <span>Visit Research Hub</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </section>

        {/* DISCLAIMER */}
        <section className="max-w-4xl mx-auto">
          <ResearchDisclaimer />
        </section>
      </div>
    </Layout>
  );
}
