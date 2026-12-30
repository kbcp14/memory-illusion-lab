import React from "react";
import Link from "next/link";
import {
  BookOpen,
  Brain,
  Database,
  Cpu,
  ShieldAlert,
  ArrowRight,
  ExternalLink,
  Layers,
  CheckCircle2,
  AlertTriangle,
} from "lucide-react";
import { Layout } from "../components/Layout";
import { ResearchDisclaimer } from "../components/ResearchDisclaimer";

export default function AboutResearchPage() {
  return (
    <Layout showSidebar={true} title="About Research — Memory Illusion Lab">
      <div className="max-w-4xl mx-auto space-y-10 py-4">
        {/* Header */}
        <div className="pb-4 border-b border-slate-200">
          <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
            Cognitive Psychology & AI
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
            About the Research & Methodology
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Understanding the cognitive mechanisms of false memory, the Deese–Roediger–McDermott paradigm, and the GRU deep learning implementation.
          </p>
        </div>

        {/* 1. What is Memory Distortion? */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-700">
              <Brain className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">What is Memory Distortion?</h2>
              <p className="text-xs text-slate-500">The reconstructive nature of human cognition</p>
            </div>
          </div>

          <div className="text-xs text-slate-600 leading-relaxed space-y-3">
            <p>
              Human memory is not a veridical video recording of past experiences. Instead, cognitive psychology demonstrates that remembering is an active, reconstructive process. People routinely forget presented details, blend disparate episodes, or remember events and words that were never presented.
            </p>
            <p>
              These memory distortions are governed by semantic associations, schematic expectations, presentation intervals, and retention delays. Studying how memory errors occur provides foundational insight into how human knowledge networks are organized and accessed.
            </p>
          </div>
        </section>

        {/* 2. The DRM Paradigm */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-accent-50 border border-accent-100 flex items-center justify-center text-accent-700">
              <Layers className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">The Deese–Roediger–McDermott (DRM) Paradigm</h2>
              <p className="text-xs text-slate-500">The standard laboratory methodology for studying false memories</p>
            </div>
          </div>

          <div className="text-xs text-slate-600 leading-relaxed space-y-3">
            <p>
              Developed by Deese (1959) and revived by Roediger and McDermott (1995), the DRM paradigm is one of the most replicable protocols in cognitive science:
            </p>
            <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl space-y-2">
              <div className="font-semibold text-slate-900">Classic DRM Example:</div>
              <p>
                Participants are presented with a list of strongly related associates:
              </p>
              <div className="font-mono text-[11px] bg-white border border-slate-200 rounded-xl p-2.5 text-slate-800">
                bed, pillow, rest, awake, tired, dream, snore, yawn
              </div>
              <p>
                The primary semantic associate—the <strong>critical lure</strong> word <code className="font-bold text-indigo-700">&quot;sleep&quot;</code>—is intentionally omitted from presentation.
              </p>
              <p>
                During later recall or recognition tests, participants frequently recall &quot;sleep&quot; with high subjective confidence, genuinely believing it was presented.
              </p>
            </div>
          </div>
        </section>

        {/* 3. The Dataset */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-700">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">The Empirical Research Dataset</h2>
              <p className="text-xs text-slate-500">OSF Large-Scale DRM Sleep & Retention Study</p>
            </div>
          </div>

          <div className="text-xs text-slate-600 leading-relaxed space-y-3">
            <p>
              This project uses an authentic research dataset from the Open Science Framework (OSF):
            </p>
            <ul className="list-disc list-inside space-y-1.5 pl-2 text-slate-700">
              <li><strong>Source:</strong> OSF DRM False Memory Study (Mak, 2024)</li>
              <li><strong>Publication DOI:</strong>{" "}
                <a
                  href="https://doi.org/10.5334/jopd.98"
                  target="_blank"
                  rel="noreferrer"
                  className="text-indigo-600 underline font-semibold"
                >
                  10.5334/jopd.98
                </a>
              </li>
              <li><strong>OSF Repository:</strong>{" "}
                <a
                  href="https://osf.io/p5jrh/"
                  target="_blank"
                  rel="noreferrer"
                  className="text-indigo-600 underline font-semibold inline-flex items-center gap-1"
                >
                  <span>https://osf.io/p5jrh/</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </li>
              <li><strong>Participants:</strong> 488 participants in confirmatory analysis (534 total collected).</li>
              <li><strong>Observations:</strong> 9,760 participant-lure trials across 20 distinct DRM lists.</li>
              <li><strong>Retention Conditions:</strong> Immediate test, 12-hour wake retention, and 12-hour sleep retention.</li>
            </ul>
          </div>
        </section>

        {/* 4. Why Use a GRU Deep Learning Model? */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-purple-50 border border-purple-100 flex items-center justify-center text-purple-700">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">Why a Gated Recurrent Unit (GRU)?</h2>
              <p className="text-xs text-slate-500">Capturing sequential semantic momentum</p>
            </div>
          </div>

          <div className="text-xs text-slate-600 leading-relaxed space-y-3">
            <p>
              Words in the DRM paradigm are presented sequentially, not as an unordered bag of words. A Gated Recurrent Unit (GRU) neural network was selected because:
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl space-y-1">
                <div className="font-semibold text-slate-900">Sequential Recurrent Gates</div>
                <p className="text-[11px] text-slate-600">
                  Maintains hidden activation states that evolve as each successive associate is presented, mirroring cognitive spreading activation.
                </p>
              </div>

              <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl space-y-1">
                <div className="font-semibold text-slate-900">Learned Word Embeddings</div>
                <p className="text-[11px] text-slate-600">
                  Projects the 182-token vocabulary into a continuous vector space where semantically clustered terms reinforce lure activation.
                </p>
              </div>
            </div>
            <p>
              In our held-out test evaluation, the GRU achieved an ROC-AUC of <strong>0.6104</strong>, outperforming both the static Feedforward Neural Network (0.5156) and the Random Forest pre-recall baseline (0.5913).
            </p>
          </div>
        </section>

        {/* 5. What the System Can and Cannot Predict */}
        <section className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <h2 className="text-lg font-bold text-slate-900">Scope of Capabilities & Limitations</h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-4 bg-emerald-50/60 border border-emerald-200 rounded-2xl space-y-2">
              <div className="font-bold text-emerald-900 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                What the Platform CAN Estimate
              </div>
              <ul className="space-y-1.5 list-disc list-inside text-emerald-800 leading-relaxed">
                <li>Estimated probability of critical lure activation given a specific 8-word sequence and condition.</li>
                <li>Comparison of behavioral recall patterns against empirical benchmarks from 488 participants.</li>
                <li>Quantitative scoring of correct recalls, critical lures, intrusions, and recognition hits vs. false alarms.</li>
              </ul>
            </div>

            <div className="p-4 bg-rose-50/60 border border-rose-200 rounded-2xl space-y-2">
              <div className="font-bold text-rose-900 flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-rose-600" />
                What the Platform CANNOT Do
              </div>
              <ul className="space-y-1.5 list-disc list-inside text-rose-800 leading-relaxed">
                <li>Provide a clinical diagnosis of memory impairment or neurological conditions.</li>
                <li>Measure individual general intelligence or working memory capacity.</li>
                <li>Guarantee whether an individual participant will or will not experience a false memory on any single trial.</li>
              </ul>
            </div>
          </div>
        </section>

        <ResearchDisclaimer />
      </div>
    </Layout>
  );
}
