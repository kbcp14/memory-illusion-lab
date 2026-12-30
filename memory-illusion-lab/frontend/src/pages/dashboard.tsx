import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Brain,
  BrainCircuit,
  Eye,
  Clock,
  ArrowRight,
  TrendingUp,
  Sparkles,
  Database,
  Lightbulb,
  CheckCircle2,
  Users,
  Layers,
  FlaskConical,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  CartesianGrid,
} from "recharts";
import { Layout } from "../components/Layout";
import { DashboardCard } from "../components/DashboardCard";
import { MetricCard } from "../components/MetricCard";
import { LoadingState } from "../components/LoadingState";
import { ErrorState } from "../components/ErrorState";
import { ResearchDisclaimer } from "../components/ResearchDisclaimer";
import { api } from "../services/api";
import { DatasetSummary, ConditionStats, LureStats } from "../types/api";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DatasetSummary | null>(null);
  const [conditions, setConditions] = useState<ConditionStats[]>([]);
  const [topLures, setTopLures] = useState<LureStats[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [sumData, condData, luresData] = await Promise.all([
        api.getDatasetSummary(),
        api.getFalseRecallByCondition(),
        api.getTopCriticalLures(5),
      ]);
      setSummary(sumData);
      setConditions(condData);
      setTopLures(luresData);
    } catch (err: any) {
      console.error("Dashboard fetch error:", err);
      setError(err?.message || "Failed to load dashboard data from backend.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) {
    return (
      <Layout showSidebar={true} title="Lab Dashboard — Memory Illusion Lab">
        <LoadingState message="Connecting to research backend and loading cognitive benchmarks..." />
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout showSidebar={true} title="Lab Dashboard — Memory Illusion Lab">
        <div className="max-w-2xl mx-auto py-12">
          <ErrorState
            title="Backend Data Unavailable"
            message={error}
            onRetry={fetchData}
          />
        </div>
      </Layout>
    );
  }

  const conditionChartData = conditions.map((c) => ({
    name: c.condition.charAt(0).toUpperCase() + c.condition.slice(1),
    rate: Number((c.false_recall_rate * 100).toFixed(1)),
  }));

  const lureChartData = topLures.map((l) => ({
    word: l.lure_word.toUpperCase(),
    rate: Number((l.false_recall_rate * 100).toFixed(1)),
  }));

  return (
    <Layout showSidebar={true} title="Lab Dashboard — Memory Illusion Lab">
      <div className="space-y-10">
        {/* WELCOME SECTION */}
        <div className="bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1.5">
              <span className="text-xs font-bold uppercase tracking-wider text-accent-400">
                Cognitive Psychology Laboratory
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
                Welcome to the Memory Illusion Lab
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 max-w-2xl leading-relaxed">
                Test your own memory reliability through interactive experiments, then discover how cognitive associative networks and deep learning models evaluate semantic vulnerability.
              </p>
            </div>
            <Link
              href="/experiments/word-association"
              className="shrink-0 inline-flex items-center gap-2 px-5 py-3 rounded-2xl bg-white text-slate-900 font-semibold text-xs hover:bg-slate-100 transition-all shadow-sm"
            >
              <FlaskConical className="w-4 h-4 text-indigo-600" />
              <span>Start False Memory Test</span>
            </Link>
          </div>
        </div>

        {/* THREE EXPERIMENT CARDS */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-bold text-slate-900">Choose an Experiment</h2>
              <p className="text-xs text-slate-500">Select a cognitive memory protocol to test yourself.</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Experiment 1 */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm hover:shadow-md hover:border-slate-300 transition-all flex flex-col justify-between group">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-2xl bg-slate-900 flex items-center justify-center text-white group-hover:scale-105 transition-transform">
                    <BrainCircuit className="w-5 h-5 text-accent-400" />
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                    DRM Paradigm
                  </span>
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 text-base group-hover:text-indigo-950 transition-colors">
                    False Memory Test
                  </h3>
                  <p className="text-xs text-slate-600 font-medium mt-0.5">
                    &quot;Can you remember a word that was never shown?&quot;
                  </p>
                  <p className="text-xs text-slate-500 mt-2 leading-relaxed">
                    Study 8 semantically linked words and experience whether your brain spontaneously invents the missing central lure word.
                  </p>
                </div>
              </div>
              <div className="pt-5 mt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-[11px] text-slate-600 font-medium">3 mins • Deep Learning Active</span>
                <Link
                  href="/experiments/word-association"
                  className="inline-flex items-center gap-1 text-xs font-semibold px-3 py-1.5 rounded-lg bg-slate-900 text-white hover:bg-slate-800 transition-colors"
                >
                  <span>Start Test</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            {/* Experiment 2 */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm hover:shadow-md hover:border-slate-300 transition-all flex flex-col justify-between group">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-2xl bg-slate-900 flex items-center justify-center text-white group-hover:scale-105 transition-transform">
                    <Eye className="w-5 h-5 text-accent-400" />
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                    Real Images &amp; SDT
                  </span>
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 text-base group-hover:text-indigo-950 transition-colors">
                    Visual Memory Test
                  </h3>
                  <p className="text-xs text-slate-600 font-medium mt-0.5">
                    &quot;Can you distinguish familiar images from new ones?&quot;
                  </p>
                  <p className="text-xs text-slate-500 mt-2 leading-relaxed">
                    Study an array of actual pictorial objects and test your perceptual recognition against unseen distractor foils using Signal Detection ($d&apos;$).
                  </p>
                </div>
              </div>
              <div className="pt-5 mt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-[11px] text-slate-600 font-medium">2 mins &bull; Behavioral Scoring</span>
                <Link
                  href="/experiments/visual-memory"
                  className="inline-flex items-center gap-1 text-xs font-semibold px-3 py-1.5 rounded-lg bg-slate-900 text-white hover:bg-slate-800 transition-colors"
                >
                  <span>Start Test</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            {/* Experiment 3 */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm hover:shadow-md hover:border-slate-300 transition-all flex flex-col justify-between group">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-2xl bg-slate-900 flex items-center justify-center text-white group-hover:scale-105 transition-transform">
                    <Clock className="w-5 h-5 text-accent-400" />
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                    4 &times; 4 Spatial Grid
                  </span>
                </div>
                <div>
                  <h3 className="font-bold text-slate-900 text-base group-hover:text-indigo-950 transition-colors">
                    Spatial Memory &amp; Retention
                  </h3>
                  <p className="text-xs text-slate-600 font-medium mt-0.5">
                    &quot;Can you reconstruct object locations on a grid?&quot;
                  </p>
                  <p className="text-xs text-slate-500 mt-2 leading-relaxed">
                    Memorize object coordinates on a 4 &times; 4 grid, solve a 15-second distractor arithmetic challenge, and reconstruct the spatial layout.
                  </p>
                </div>
              </div>
              <div className="pt-5 mt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-[11px] text-slate-600 font-medium">2 mins &bull; Coordinate Scoring</span>
                <Link
                  href="/experiments/memory-delay"
                  className="inline-flex items-center gap-1 text-xs font-semibold px-3 py-1.5 rounded-lg bg-slate-900 text-white hover:bg-slate-800 transition-colors"
                >
                  <span>Start Test</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          </div>
        </div>

        {/* SHORT RESEARCH HIGHLIGHTS (Clean & Compact) */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-7 shadow-sm space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                Empirical Research Highlights
              </span>
              <h2 className="text-base font-bold text-slate-900 mt-0.5">
                Key Findings from 488 Human Participants
              </h2>
            </div>
            <Link
              href="/research"
              className="text-xs font-semibold text-indigo-700 hover:text-indigo-950 flex items-center gap-1"
            >
              <span>View full technical research</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 pt-1">
            <div className="p-3 bg-slate-50 border border-slate-100 rounded-2xl">
              <div className="text-2xl font-bold text-slate-900">488</div>
              <div className="text-xs font-semibold text-slate-700 mt-0.5">Verified Participants</div>
              <div className="text-[11px] text-slate-500">OSF Confirmatory Study</div>
            </div>

            <div className="p-3 bg-slate-50 border border-slate-100 rounded-2xl">
              <div className="text-2xl font-bold text-slate-900">9,760</div>
              <div className="text-xs font-semibold text-slate-700 mt-0.5">Experimental Trials</div>
              <div className="text-[11px] text-slate-500">20 DRM word lists tested</div>
            </div>

            <div className="p-3 bg-slate-50 border border-slate-100 rounded-2xl">
              <div className="text-2xl font-bold text-slate-900">12.9%</div>
              <div className="text-xs font-semibold text-slate-700 mt-0.5">Average False Recall</div>
              <div className="text-[11px] text-slate-500">Lure intrusion frequency</div>
            </div>

            <div className="p-3 bg-indigo-50/60 border border-indigo-100 rounded-2xl">
              <div className="text-2xl font-bold text-indigo-950">0.610</div>
              <div className="text-xs font-semibold text-indigo-900 mt-0.5">GRU Pre-Recall ROC-AUC</div>
              <div className="text-[11px] text-indigo-700">Sequence model baseline</div>
            </div>
          </div>
        </div>

        {/* MAXIMUM 2 PROMINENT CHARTS (Simplified Overview) */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Chart 1: Conditions */}
          <DashboardCard
            title="False Recall Across Conditions"
            subtitle="Comparing empirical false recall rates across study conditions"
          >
            <div className="h-56 w-full pt-1">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={conditionChartData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                  <XAxis dataKey="name" tick={{ fontSize: 12, fill: "#475569" }} axisLine={{ stroke: "#CBD5E1" }} tickLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: "#475569" }} unit="%" domain={[0, 20]} axisLine={false} tickLine={false} />
                  <Tooltip
                    formatter={(val: any) => [`${val}%`, "False Recall Rate"]}
                    contentStyle={{ backgroundColor: "#0F172A", borderRadius: "0.75rem", color: "#F8FAFC", border: "none", fontSize: "12px" }}
                  />
                  <Bar dataKey="rate" radius={[6, 6, 0, 0]}>
                    {conditionChartData.map((_, i) => (
                      <Cell key={i} fill={i === 0 ? "#6366F1" : i === 1 ? "#0D9488" : "#8B5CF6"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-[11px] text-slate-500 pt-3 border-t border-slate-100">
              Immediate recall (12.8%) vs Wake delay (12.5%) vs Sleep delay (13.6%). Sleep consolidation marginally strengthens associative networks.
            </p>
          </DashboardCard>

          {/* Chart 2: Top Critical Lures */}
          <DashboardCard
            title="Top 5 Vulnerable Critical Lures"
            subtitle="Words that participants most frequently misremember seeing"
          >
            <div className="h-56 w-full pt-1">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={lureChartData} layout="vertical" margin={{ top: 5, right: 20, left: 20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E2E8F0" />
                  <XAxis type="number" unit="%" domain={[0, 35]} tick={{ fontSize: 11, fill: "#475569" }} axisLine={{ stroke: "#CBD5E1" }} tickLine={false} />
                  <YAxis type="category" dataKey="word" tick={{ fontSize: 11, fill: "#1E293B", fontWeight: 600 }} width={55} axisLine={false} tickLine={false} />
                  <Tooltip
                    formatter={(val: any) => [`${val}%`, "Vulnerability Rate"]}
                    contentStyle={{ backgroundColor: "#0F172A", borderRadius: "0.75rem", color: "#F8FAFC", border: "none", fontSize: "12px" }}
                  />
                  <Bar dataKey="rate" fill="#0D9488" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-[11px] text-slate-500 pt-3 border-t border-slate-100">
              &quot;COLD&quot; triggers false recall in 27.7% of trials due to dense semantic clustering of associates.
            </p>
          </DashboardCard>
        </div>

        {/* MEMORY LAB INSIGHTS PREVIEW */}
        <div className="bg-slate-50 border border-slate-200 rounded-3xl p-6 sm:p-8 space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                Cognitive Psychology Insights
              </span>
              <h2 className="text-lg font-bold text-slate-900 mt-0.5">
                Understand How Your Mind Works
              </h2>
            </div>
            <Link
              href="/insights"
              className="inline-flex items-center gap-1 text-xs font-semibold text-slate-900 hover:text-indigo-950 underline underline-offset-4"
            >
              <span>Explore all insights</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <Link
              href="/insights#spreading-activation"
              className="bg-white p-4 rounded-2xl border border-slate-200 hover:border-slate-300 shadow-sm transition-all space-y-1.5 block group"
            >
              <h4 className="font-bold text-slate-900 text-xs group-hover:text-indigo-600 transition-colors">
                Why do false memories occur?
              </h4>
              <p className="text-[11px] text-slate-500 leading-relaxed">
                Learn how interconnected associative nodes automatically activate unpresented concepts in the brain.
              </p>
            </Link>

            <Link
              href="/insights#fluency-heuristic"
              className="bg-white p-4 rounded-2xl border border-slate-200 hover:border-slate-300 shadow-sm transition-all space-y-1.5 block group"
            >
              <h4 className="font-bold text-slate-900 text-xs group-hover:text-indigo-600 transition-colors">
                Why are we confident even when wrong?
              </h4>
              <p className="text-[11px] text-slate-500 leading-relaxed">
                Discover cognitive fluency and source-monitoring errors that produce genuine feeling memories.
              </p>
            </Link>

            <Link
              href="/insights#reconstructive-memory"
              className="bg-white p-4 rounded-2xl border border-slate-200 hover:border-slate-300 shadow-sm transition-all space-y-1.5 block group"
            >
              <h4 className="font-bold text-slate-900 text-xs group-hover:text-indigo-600 transition-colors">
                What is reconstructive memory?
              </h4>
              <p className="text-[11px] text-slate-500 leading-relaxed">
                Why the brain stitches together past memory fragments with current expectations and context.
              </p>
            </Link>
          </div>
        </div>

        {/* RESEARCH HUB LINK */}
        <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="space-y-1 text-center sm:text-left">
            <h3 className="font-bold text-slate-900 text-sm">
              Looking for Technical Data & Deep Learning Evals?
            </h3>
            <p className="text-xs text-slate-500">
              The full research materials—including ROC-AUC, PR-AUC, Gini feature importances, and statistical tables—have been organized in the Research Hub.
            </p>
          </div>
          <Link
            href="/research"
            className="shrink-0 inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
          >
            <span>Open Research Hub</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <ResearchDisclaimer />
      </div>
    </Layout>
  );
}
