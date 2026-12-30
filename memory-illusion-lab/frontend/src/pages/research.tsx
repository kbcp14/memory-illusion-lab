import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Cpu,
  BarChart2,
  TrendingUp,
  ShieldAlert,
  Info,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Sparkles,
  BookOpen,
  Database,
  Layers,
  Activity,
  FileText,
  Clock,
  HelpCircle,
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
  Legend,
} from "recharts";
import { Layout } from "../components/Layout";
import { LoadingState } from "../components/LoadingState";
import { ErrorState } from "../components/ErrorState";
import { ResearchDisclaimer } from "../components/ResearchDisclaimer";
import { api } from "../services/api";
import {
  ModelMetric,
  ModelComparison,
  FeatureImportance,
  ConditionStats,
  LureStats,
  RetentionComparison,
  MemoryDistortionSummary,
} from "../types/api";

export default function ResearchHubPage() {
  const [activeTab, setActiveTab] = useState<"overview" | "empirical" | "models" | "limitations">("overview");

  // Model data
  const [metrics, setMetrics] = useState<ModelMetric[]>([]);
  const [comparison, setComparison] = useState<ModelComparison | null>(null);
  const [importance, setImportance] = useState<FeatureImportance | null>(null);

  // Empirical data
  const [conditions, setConditions] = useState<ConditionStats[]>([]);
  const [topLures, setTopLures] = useState<LureStats[]>([]);
  const [retention, setRetention] = useState<RetentionComparison | null>(null);
  const [distortion, setDistortion] = useState<MemoryDistortionSummary | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    Promise.all([
      api.getModelMetrics().catch(() => []),
      api.getModelComparison().catch(() => null),
      api.getFeatureImportance().catch(() => null),
      api.getFalseRecallByCondition().catch(() => []),
      api.getTopCriticalLures(12).catch(() => []),
      api.getRetentionComparison().catch(() => null),
      api.getMemoryDistortionSummary().catch(() => null),
    ])
      .then(([m, comp, imp, cond, lures, ret, dist]) => {
        if (mounted) {
          setMetrics(m as ModelMetric[]);
          setComparison(comp as ModelComparison | null);
          setImportance(imp as FeatureImportance | null);
          setConditions(cond as ConditionStats[]);
          setTopLures(lures as LureStats[]);
          setRetention(ret as RetentionComparison | null);
          setDistortion(dist as MemoryDistortionSummary | null);
        }
      })
      .catch((err) => {
        if (mounted) setError(err?.message || "Failed to load research data.");
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, []);

  if (loading) {
    return (
      <Layout showSidebar={true} title="Research Hub — Memory Illusion Lab">
        <LoadingState message="Retrieving empirical dataset statistics and model evaluation benchmarks..." />
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout showSidebar={true} title="Research Hub — Memory Illusion Lab">
        <ErrorState title="Research Hub Unavailable" message={error} />
      </Layout>
    );
  }

  // Pre vs Post chart data
  const comparisonChartData = metrics.map((m) => {
    const rawName = m.model_name || (m as any).model || "Model";
    return {
      name: `${rawName.toUpperCase()} (${m.setting === "pre_recall" ? "Pre" : "Post"})`,
      roc_auc: Number((m.roc_auc ?? 0).toFixed(4)),
      pr_auc: Number((m.pr_auc ?? 0).toFixed(4)),
      f1: Number((m.f1 ?? 0).toFixed(4)),
      setting: m.setting,
    };
  });

  // Feature importance data
  const featureData = (importance?.post_recall_features || [])
    .filter((f) => f && f.feature != null && f.importance != null)
    .map((f) => ({
      feature: (f.feature ?? "").replace(/_/g, " "),
      importance: Number(((f.importance ?? 0) * 100).toFixed(1)),
    }));

  // Condition chart data
  const conditionChartData = conditions
    .filter((c) => c && c.condition != null)
    .map((c) => ({
      name: (c.condition ?? "").charAt(0).toUpperCase() + (c.condition ?? "").slice(1),
      rate: Number(((c.false_recall_rate ?? 0) * 100).toFixed(1)),
      observations: c.n_observations ?? 0,
    }));

  return (
    <Layout showSidebar={true} title="Research Hub — Memory Illusion Lab">
      <div className="space-y-8">
        {/* Header */}
        <div className="pb-6 border-b border-slate-200">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-accent-700">
            <BookOpen className="w-4 h-4" />
            <span>Scientific Documentation & Methodology</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
            Research & Benchmarks Hub
          </h1>
          <p className="text-slate-600 text-sm mt-1 max-w-3xl leading-relaxed">
            Transparent documentation of our empirical dataset from the Open Science Framework (OSF),
            experimental conditions, pre-recall deep learning models (GRU), and retrospective machine learning analyses.
          </p>

          {/* Navigation Tabs */}
          <div className="flex flex-wrap gap-2 mt-6">
            <button
              onClick={() => setActiveTab("overview")}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                activeTab === "overview"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              Dataset & Methodology
            </button>
            <button
              onClick={() => setActiveTab("empirical")}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                activeTab === "empirical"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              Empirical Findings ({conditions.length} Conditions)
            </button>
            <button
              onClick={() => setActiveTab("models")}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                activeTab === "models"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              Machine Learning Benchmarks
            </button>
            <button
              onClick={() => setActiveTab("limitations")}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                activeTab === "limitations"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              Pre vs. Post & Limitations
            </button>
          </div>
        </div>

        {/* TAB 1: OVERVIEW & DATASET */}
        {activeTab === "overview" && (
          <div className="space-y-6">
            {/* Summary Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-600">Sample Size</div>
                <div className="text-3xl font-extrabold text-slate-900 mt-1">488</div>
                <div className="text-xs text-slate-600 mt-0.5">Confirmatory analysis participants</div>
              </div>
              <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-600">Total Observations</div>
                <div className="text-3xl font-extrabold text-slate-900 mt-1">9,760</div>
                <div className="text-xs text-slate-600 mt-0.5">Participant-lure trial responses</div>
              </div>
              <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-600">Standardized Lists</div>
                <div className="text-3xl font-extrabold text-slate-900 mt-1">20</div>
                <div className="text-xs text-slate-600 mt-0.5">Normed DRM associative lists</div>
              </div>
              <div className="bg-white border border-slate-200 rounded-2xl p-5 shadow-sm">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-600">Baseline False Recall</div>
                <div className="text-3xl font-extrabold text-accent-700 mt-1">12.9%</div>
                <div className="text-xs text-slate-600 mt-0.5">Mean critical lure recall rate</div>
              </div>
            </div>

            {/* Methodology Narrative */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-6">
              <div className="flex items-center gap-2">
                <Database className="w-5 h-5 text-accent-700" />
                <h2 className="text-xl font-bold text-slate-900">Research Dataset & Experimental Design</h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm text-slate-600 leading-relaxed">
                <div className="space-y-3">
                  <h3 className="font-bold text-slate-900">Deese–Roediger–McDermott (DRM) Paradigm</h3>
                  <p>
                    The Deese–Roediger–McDermott paradigm is a well-established cognitive psychology experimental procedure
                    used to study false memory in humans. Participants study lists of words that are all semantically related to
                    an unpresented central word, known as the <em>critical lure</em>.
                  </p>
                  <p>
                    When tested with free recall, participants consistently report remembering the critical lure word with high
                    confidence, even though it was never presented during the study phase.
                  </p>
                </div>
                <div className="space-y-3">
                  <h3 className="font-bold text-slate-900">Participant-Level Split & Data Integrity</h3>
                  <p>
                    The dataset was partitioned at the <strong>participant level</strong> into train, validation, and test sets.
                    This prevents data leakage: all trials for any individual participant appear in exactly one partition.
                  </p>
                  <p>
                    Every evaluation metric reported on this platform is calculated on the strictly held-out test set
                    comprising participants whose data the models never encountered during training or validation.
                  </p>
                </div>
              </div>

              <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl flex items-start gap-3 text-xs text-slate-600">
                <Info className="w-5 h-5 text-accent-700 shrink-0 mt-0.5" />
                <div>
                  <strong className="text-slate-900">Open Science Framework (OSF) Provenance:</strong> The underlying data
                  originates from published open-science psychological research investigating the interaction between sleep,
                  wakefulness, and associative memory consolidation.
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: EMPIRICAL FINDINGS */}
        {activeTab === "empirical" && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Conditions Chart */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-slate-900 text-base">False Recall Rate by Experimental Condition</h3>
                    <p className="text-xs text-slate-600">Observed empirical rates across retention conditions</p>
                  </div>
                  <Activity className="w-4 h-4 text-accent-700" />
                </div>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={conditionChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                      <YAxis unit="%" tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(val: number) => [`${val}%`, "False Recall Rate"]} />
                      <Bar dataKey="rate" fill="#0f766e" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3 rounded-xl border border-slate-100">
                  Across 9,760 observations in the OSF dataset, critical lure false recall rates were{" "}
                  <strong>12.76%</strong> in the immediate condition, <strong>12.54%</strong> following a 12-hour wake retention interval,
                  and <strong>13.63%</strong> following a 12-hour overnight sleep retention interval (overall baseline: <strong>12.92%</strong>).
                </div>
              </div>

              {/* Top Lures Chart */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-slate-900 text-base">Top Critical Lure Vulnerability</h3>
                    <p className="text-xs text-slate-600">Lures that elicited the highest empirical false recall rates</p>
                  </div>
                  <AlertTriangle className="w-4 h-4 text-rose-600" />
                </div>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={topLures.slice(0, 8).map((l) => ({
                        lure: l.lure_word.toUpperCase(),
                        rate: Number((l.false_recall_rate * 100).toFixed(1)),
                      }))}
                      margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="lure" tick={{ fontSize: 11 }} />
                      <YAxis unit="%" tick={{ fontSize: 11 }} />
                      <Tooltip formatter={(val: number) => [`${val}%`, "Empirical False Recall"]} />
                      <Bar dataKey="rate" fill="#dc2626" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3 rounded-xl border border-slate-100">
                  Lures such as <strong>COLD (27.7%)</strong>, <strong>RIVER (18.2%)</strong>, <strong>CHAIR (17.4%)</strong>,{" "}
                  <strong>DOCTOR (17.0%)</strong>, <strong>SMOKE (16.2%)</strong>, <strong>SLEEP (16.0%)</strong>, and{" "}
                  <strong>NEEDLE (14.8%)</strong> induce higher false recall due to dense backward associative strength.
                </div>
              </div>
            </div>

            {/* Empirical Summary Table */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm overflow-x-auto">
              <h3 className="font-bold text-slate-900 text-base mb-4">Complete Condition Statistics</h3>
              <table className="w-full text-left text-xs text-slate-600">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-900 uppercase font-semibold">
                    <th className="py-2.5 px-3">Condition</th>
                    <th className="py-2.5 px-3">Total Observations</th>
                    <th className="py-2.5 px-3">False Recall Rate</th>
                    <th className="py-2.5 px-3">Description</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {conditions.map((c) => (
                    <tr key={c.condition} className="hover:bg-slate-50">
                      <td className="py-2.5 px-3 font-semibold text-slate-900 capitalize">{c.condition}</td>
                      <td className="py-2.5 px-3">{c.n_observations.toLocaleString()}</td>
                      <td className="py-2.5 px-3 font-bold text-accent-700">
                        {((c.false_recall_rate || 0) * 100).toFixed(1)}%
                      </td>
                      <td className="py-2.5 px-3 text-slate-500">
                        {c.condition === "immediate"
                          ? "Test administered immediately following presentation"
                          : c.condition === "wake"
                          ? "12-hour daytime wakefulness retention delay"
                          : "12-hour overnight sleep retention interval"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* TAB 3: MACHINE LEARNING BENCHMARKS */}
        {activeTab === "models" && (
          <div className="space-y-6">
            {/* Primary Model Comparison Table */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <div>
                  <h3 className="font-bold text-slate-900 text-base">Model Performance Comparison (Held-Out Test Set)</h3>
                  <p className="text-xs text-slate-600">
                    Comparing pre-recall sequence models against retrospective post-recall classifiers
                  </p>
                </div>
                <span className="text-[10px] font-bold px-2 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-lg">
                  Phase 2 Verified
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-900 uppercase font-semibold">
                      <th className="py-3 px-3">Model Architecture</th>
                      <th className="py-3 px-3">Setting</th>
                      <th className="py-3 px-3">ROC-AUC</th>
                      <th className="py-3 px-3">PR-AUC</th>
                      <th className="py-3 px-3">F1 Score</th>
                      <th className="py-3 px-3">Accuracy</th>
                      <th className="py-3 px-3">Role</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    <tr className="bg-emerald-50/50 hover:bg-emerald-50">
                      <td className="py-3 px-3 font-bold text-slate-900 flex items-center gap-1.5">
                        <Sparkles className="w-3.5 h-3.5 text-accent-700" />
                        GRU Sequence Model
                      </td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-blue-100 text-blue-800 text-[10px] font-bold">
                          Pre-Recall
                        </span>
                      </td>
                      <td className="py-3 px-3 font-bold text-emerald-700 text-sm">0.6104</td>
                      <td className="py-3 px-3 font-semibold">0.1798</td>
                      <td className="py-3 px-3 font-semibold">0.2377</td>
                      <td className="py-3 px-3">59.3%</td>
                      <td className="py-3 px-3 text-slate-600">
                        <strong>Primary Pre-Recall Model</strong> (Live experiment inference)
                      </td>
                    </tr>
                    <tr className="hover:bg-slate-50">
                      <td className="py-3 px-3 font-medium text-slate-900">Random Forest</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-blue-100 text-blue-800 text-[10px] font-bold">
                          Pre-Recall
                        </span>
                      </td>
                      <td className="py-3 px-3 font-semibold text-slate-900">0.5913</td>
                      <td className="py-3 px-3">0.1685</td>
                      <td className="py-3 px-3">0.2270</td>
                      <td className="py-3 px-3">48.5%</td>
                      <td className="py-3 px-3 text-slate-500">Baseline tabular classifier</td>
                    </tr>
                    <tr className="hover:bg-slate-50">
                      <td className="py-3 px-3 font-medium text-slate-900">Feedforward Network</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-blue-100 text-blue-800 text-[10px] font-bold">
                          Pre-Recall
                        </span>
                      </td>
                      <td className="py-3 px-3 font-semibold text-slate-900">0.5156</td>
                      <td className="py-3 px-3">0.1192</td>
                      <td className="py-3 px-3">0.2058</td>
                      <td className="py-3 px-3">25.4%</td>
                      <td className="py-3 px-3 text-slate-500">Baseline neural architecture</td>
                    </tr>
                    <tr className="bg-amber-50/40 hover:bg-amber-50/60">
                      <td className="py-3 px-3 font-bold text-slate-900">Random Forest</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-900 text-[10px] font-bold">
                          Post-Recall
                        </span>
                      </td>
                      <td className="py-3 px-3 font-bold text-amber-700 text-sm">0.8454</td>
                      <td className="py-3 px-3 font-semibold">0.3788</td>
                      <td className="py-3 px-3 font-semibold">0.4560</td>
                      <td className="py-3 px-3">77.4%</td>
                      <td className="py-3 px-3 text-slate-600">
                        <strong>Retrospective Analysis Only</strong> (Uses studied_recall_rate)
                      </td>
                    </tr>
                    <tr className="hover:bg-slate-50">
                      <td className="py-3 px-3 font-medium text-slate-900">Feedforward Network</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-900 text-[10px] font-bold">
                          Post-Recall
                        </span>
                      </td>
                      <td className="py-3 px-3 font-semibold text-slate-900">0.8143</td>
                      <td className="py-3 px-3">0.2802</td>
                      <td className="py-3 px-3">0.4399</td>
                      <td className="py-3 px-3">78.0%</td>
                      <td className="py-3 px-3 text-slate-500">Retrospective neural benchmark</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            {/* Model Charts Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* ROC-AUC & PR-AUC Comparison Bar Chart */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <h3 className="font-bold text-slate-900 text-base">Test Set ROC-AUC by Model & Setting</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={comparisonChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                      <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                      <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="roc_auc" fill="#0f766e" radius={[6, 6, 0, 0]} name="ROC-AUC" />
                      <Bar dataKey="pr_auc" fill="#0284c7" radius={[6, 6, 0, 0]} name="PR-AUC" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  The pre-recall GRU (0.6104) outperforms pre-recall tabular baselines (0.5913 and 0.5156) by capturing
                  sequential lexical associations across study word order.
                </p>
              </div>

              {/* Post-recall feature importance chart */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <h3 className="font-bold text-slate-900 text-base">Retrospective Feature Importance (Random Forest)</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      layout="vertical"
                      data={featureData.slice(0, 6)}
                      margin={{ top: 5, right: 20, left: 50, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#f1f5f9" />
                      <XAxis type="number" unit="%" tick={{ fontSize: 11 }} domain={[0, 50]} />
                      <YAxis dataKey="feature" type="category" tick={{ fontSize: 10 }} />
                      <Tooltip formatter={(val: number) => [`${val}%`, "Relative Importance"]} />
                      <Bar dataKey="importance" fill="#d97706" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Post-recall performance is dominated by participant recall rate during the test, which accounts for ~38%
                  of retrospective feature importance.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* TAB 4: PRE VS POST & LIMITATIONS */}
        {activeTab === "limitations" && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Pre vs Post Explanation */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-xl bg-blue-100 text-blue-800">
                    <Sparkles className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-bold text-slate-900 text-base">Pre-Recall vs. Post-Recall Distinction</h3>
                    <p className="text-xs text-slate-600">Critical methodological boundary</p>
                  </div>
                </div>

                <div className="space-y-3 text-xs text-slate-600 leading-relaxed">
                  <div className="p-3 bg-blue-50/60 rounded-xl border border-blue-100">
                    <strong className="text-blue-950 font-bold block mb-1">Pre-Recall Setting (Prospective):</strong>
                    Input features contain ONLY information available before the recall phase begins (studied word sequence,
                    word order, list ID, experimental condition, retention delay). The GRU achieves <strong>0.6104 ROC-AUC</strong>,
                    reflecting genuine prospective signal from sequence structure.
                  </div>

                  <div className="p-3 bg-amber-50/60 rounded-xl border border-amber-100">
                    <strong className="text-amber-950 font-bold block mb-1">Post-Recall Setting (Retrospective):</strong>
                    Input features include recall-derived behaviour (such as studied recall rate and word count). The Random Forest
                    achieves <strong>0.8454 ROC-AUC</strong>. This is retrospective correlation, NOT prospective prediction.
                  </div>

                  <p className="text-[11px] text-slate-500 italic">
                    The platform strictly prohibits presenting post-recall models as prospective predictions.
                  </p>
                </div>
              </div>

              {/* Research Limitations & Scientific Honesty */}
              <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-sm space-y-4">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-xl bg-rose-100 text-rose-800">
                    <ShieldAlert className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-bold text-slate-900 text-base">Research Scope & Scientific Limitations</h3>
                    <p className="text-xs text-slate-600">Responsible scientific interpretation</p>
                  </div>
                </div>

                <div className="space-y-3 text-xs text-slate-600 leading-relaxed">
                  <p>
                    <strong className="text-slate-900">Modest Prospective Predictability:</strong> Human memory reconstruction
                    is influenced by vast individual cognitive differences, prior semantic associations, attentional fluctuations,
                    and fatigue. A pre-recall ROC-AUC of 0.6104 confirms a meaningful sequential effect, but demonstrates that
                    individual memory errors cannot be deterministically forecasted.
                  </p>
                  <p>
                    <strong className="text-slate-900">Word-Only Model Scope:</strong> The GRU was trained exclusively on DRM
                    word sequences. It is never applied to visual memory or delay experiments.
                  </p>
                  <p>
                    <strong className="text-slate-900">Not a Clinical Assessment:</strong> Memory Illusion Lab is an educational
                    and cognitive research platform. Experimental scores and model estimates carry no diagnostic, neuropsychological,
                    or clinical implications.
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-slate-900 text-white rounded-3xl p-6 sm:p-8 space-y-4">
              <h3 className="text-lg font-bold">Explore the Interactive Experiments</h3>
              <p className="text-xs text-slate-300 max-w-2xl leading-relaxed">
                Experience the cognitive phenomena first-hand by participating in the DRM False Memory Test,
                Visual Memory Test, or Memory Over Time experiment.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link
                  href="/experiments/word-association"
                  className="px-4 py-2 rounded-xl bg-accent-700 text-white font-semibold text-xs hover:bg-accent-800 transition-colors"
                >
                  Start False Memory Test
                </Link>
                <Link
                  href="/experiments/visual-memory"
                  className="px-4 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white font-semibold text-xs transition-colors"
                >
                  Start Visual Memory Test
                </Link>
                <Link
                  href="/experiments/memory-delay"
                  className="px-4 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white font-semibold text-xs transition-colors"
                >
                  Start Memory Over Time
                </Link>
              </div>
            </div>
          </div>
        )}

        <ResearchDisclaimer />
      </div>
    </Layout>
  );
}
