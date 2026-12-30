import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import {
  BrainCircuit,
  ArrowRight,
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  Info,
  Clock,
  ShieldAlert,
  Send,
  X,
  Plus,
  BookOpen,
  Network,
  Cpu,
  HelpCircle,
  Layers,
} from "lucide-react";
import { Layout } from "../../components/Layout";
import { ResearchDisclaimer } from "../../components/ResearchDisclaimer";
import { LoadingState } from "../../components/LoadingState";
import { ErrorState } from "../../components/ErrorState";
import { api } from "../../services/api";
import {
  Stimulus,
  SessionResponse,
  SessionResultsResponse,
  StudyCondition,
} from "../../types/api";

type Step = "intro" | "study" | "transition" | "recall" | "results";

export default function WordAssociationExperimentPage() {
  const [step, setStep] = useState<Step>("intro");
  const [condition, setCondition] = useState<StudyCondition>("immediate");

  // Session & stimuli
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [stimuli, setStimuli] = useState<Stimulus[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);

  // Recall inputs
  const [currentInput, setCurrentInput] = useState("");
  const [recalledWords, setRecalledWords] = useState<string[]>([]);
  const [wordTimes, setWordTimes] = useState<number[]>([]);
  const recallStartRef = useRef<number>(0);

  // Submission & Results
  const [submitting, setSubmitting] = useState(false);
  const [results, setResults] = useState<SessionResultsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Presentation Timer (1.8 seconds per word)
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (step === "study" && stimuli.length > 0) {
      if (currentIndex < stimuli.length) {
        timer = setTimeout(() => {
          if (currentIndex + 1 < stimuli.length) {
            setCurrentIndex((prev) => prev + 1);
          } else {
            setStep("transition");
          }
        }, 1800);
      }
    }
    return () => clearTimeout(timer);
  }, [step, currentIndex, stimuli]);

  // Start experiment session
  const handleStart = async () => {
    setError(null);
    setSubmitting(true);
    try {
      const sess = await api.startExperiment({
        experiment_type: "word_association",
        study_condition: condition,
        retention_interval: condition === "immediate" ? "immediate" : "12h",
      });
      setSession(sess);

      const stims = await api.getStimuli(sess.session_id);
      // Stimuli are already sorted by presentation_order and exclude the critical lure from presentation
      setStimuli(stims);
      setCurrentIndex(0);
      setRecalledWords([]);
      setWordTimes([]);
      setStep("study");
    } catch (err: any) {
      console.error("Start error:", err);
      setError(err?.message || "Failed to initialize experiment session.");
    } finally {
      setSubmitting(false);
    }
  };

  // Add a word during recall
  const handleAddWord = () => {
    const trimmed = currentInput.trim().toLowerCase();
    if (!trimmed) return;
    if (recalledWords.includes(trimmed)) {
      setCurrentInput("");
      return;
    }
    const elapsed = Date.now() - recallStartRef.current;
    setRecalledWords((prev) => [...prev, trimmed]);
    setWordTimes((prev) => [...prev, elapsed]);
    setCurrentInput("");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      e.preventDefault();
      handleAddWord();
    }
  };

  const handleRemoveWord = (wordToRemove: string) => {
    const idx = recalledWords.indexOf(wordToRemove);
    if (idx !== -1) {
      setRecalledWords((prev) => prev.filter((_, i) => i !== idx));
      setWordTimes((prev) => prev.filter((_, i) => i !== idx));
    }
  };

  // Submit recall responses
  const handleSubmit = async () => {
    if (!session) return;
    setSubmitting(true);
    setError(null);

    // If input has text, add it first
    let finalWords = [...recalledWords];
    let finalTimes = [...wordTimes];
    if (currentInput.trim()) {
      const trimmed = currentInput.trim().toLowerCase();
      if (!finalWords.includes(trimmed)) {
        finalWords.push(trimmed);
        finalTimes.push(Date.now() - recallStartRef.current);
      }
    }

    if (finalWords.length === 0) {
      setError("Please enter at least one word you remember before submitting.");
      setSubmitting(false);
      return;
    }

    try {
      const payload = {
        responses: finalWords.map((word, i) => ({
          participant_response: word,
          response_time_ms: finalTimes[i] ?? 1000,
        })),
      };

      await api.submitResponses(session.session_id, payload);
      const res = await api.getResults(session.session_id);
      setResults(res);
      setStep("results");
    } catch (err: any) {
      console.error("Submit error:", err);
      setError(err?.message || "Failed to submit responses.");
    } finally {
      setSubmitting(false);
    }
  };

  // Helpers for results breakdown
  const presentedWords = stimuli
    .filter((s) => s.was_presented)
    .map((s) => s.stimulus_text.toLowerCase());

  const criticalLureWord =
    results?.scoring?.critical_lure_word?.toLowerCase() ||
    results?.ml_predictions?.[0]?.lure_word?.toLowerCase() ||
    stimuli.find((s) => s.is_critical_lure)?.stimulus_text?.toLowerCase() ||
    "";

  return (
    <Layout showSidebar={true} title="False Memory Test — Memory Illusion Lab">
      <div className="false-memory-page max-w-5xl mx-auto space-y-8">
        {/* Breadcrumb & Navigation */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-200">
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Lab Dashboard</span>
          </Link>
          <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
            DRM False Memory Paradigm
          </span>
        </div>

        {error && <ErrorState title="Experiment Error" message={error} />}

        {/* STEP 1: Introduction */}
        {step === "intro" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-8">
            <div className="space-y-3">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
                <BrainCircuit className="w-3.5 h-3.5" />
                <span>Interactive Experiment 1</span>
              </div>
              <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                Can You Remember a Word That Was Never Shown?
              </h1>
              <p className="text-slate-600 text-sm leading-relaxed max-w-2xl">
                In this classic Deese–Roediger–McDermott (DRM) experiment, you will watch a rapid sequence of 8 words.
                After studying the list, you will test your recall. See whether your brain accurately remembers the words
                or reconstructs memories that were never presented.
              </p>
            </div>

            {/* How It Works Steps */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-4 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-50 text-accent-700 font-bold text-xs flex items-center justify-center">
                  1
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Study Phase</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  8 words will appear one by one for 1.8 seconds each. Focus and commit them to memory.
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-50 text-accent-700 font-bold text-xs flex items-center justify-center">
                  2
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Free Recall</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Type every word you remember seeing, in any order. Do not consult outside notes.
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-50 text-accent-700 font-bold text-xs flex items-center justify-center">
                  3
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Discover the Illusion</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  See what actually happened, explore the cognitive psychology behind it, and view the GRU model estimate.
                </p>
              </div>
            </div>

            {/* Condition selector */}
            <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-3">
              <label className="block text-xs font-bold text-slate-800 uppercase tracking-wider">
                Select Experimental Condition
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <button
                  type="button"
                  onClick={() => setCondition("immediate")}
                  className={`p-3.5 rounded-xl border text-left transition-all ${
                    condition === "immediate"
                      ? "bg-slate-900 text-white border-slate-900 shadow-sm"
                      : "bg-white text-slate-700 border-slate-200 hover:bg-slate-100"
                  }`}
                >
                  <div className="font-bold text-xs">Immediate Recall</div>
                  <div className="text-[11px] opacity-80 mt-0.5">Test immediately after list presentation</div>
                </button>

                <button
                  type="button"
                  onClick={() => setCondition("wake")}
                  className={`p-3.5 rounded-xl border text-left transition-all ${
                    condition === "wake"
                      ? "bg-slate-900 text-white border-slate-900 shadow-sm"
                      : "bg-white text-slate-700 border-slate-200 hover:bg-slate-100"
                  }`}
                >
                  <div className="font-bold text-xs">12h Wake Retention</div>
                  <div className="text-[11px] opacity-80 mt-0.5">Simulated daytime delay condition</div>
                </button>

                <button
                  type="button"
                  onClick={() => setCondition("sleep")}
                  className={`p-3.5 rounded-xl border text-left transition-all ${
                    condition === "sleep"
                      ? "bg-slate-900 text-white border-slate-900 shadow-sm"
                      : "bg-white text-slate-700 border-slate-200 hover:bg-slate-100"
                  }`}
                >
                  <div className="font-bold text-xs">12h Sleep Retention</div>
                  <div className="text-[11px] opacity-80 mt-0.5">Simulated nocturnal consolidation</div>
                </button>
              </div>
            </div>

            {/* Start Button */}
            <div className="pt-2 flex items-center justify-between border-t border-slate-100">
              <span className="text-xs text-slate-500">Takes approximately 60–90 seconds</span>
              <button
                type="button"
                onClick={handleStart}
                disabled={submitting}
                className="inline-flex items-center gap-2 px-7 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Preparing Experiment..." : "Begin Experiment"}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: Study Phase */}
        {step === "study" && stimuli.length > 0 && (
          <div className="bg-white border border-slate-200 rounded-3xl p-10 sm:p-16 shadow-sm text-center space-y-8">
            <div className="flex items-center justify-between text-xs text-slate-600 font-semibold max-w-sm mx-auto">
              <span>Study Phase</span>
              <span>
                Word {currentIndex + 1} of {stimuli.length}
              </span>
            </div>

            {/* Progress bar */}
            <div className="w-full max-w-md mx-auto bg-slate-100 h-1.5 rounded-full overflow-hidden">
              <div
                className="bg-accent-700 h-full transition-all duration-300"
                style={{ width: `${((currentIndex + 1) / stimuli.length) * 100}%` }}
              />
            </div>

            {/* Stimulus word display */}
            <div className="py-12">
              <div className="text-5xl sm:text-7xl font-extrabold tracking-tight text-slate-900 capitalize animate-in fade-in zoom-in-95 duration-200">
                {stimuli[currentIndex]?.stimulus_text}
              </div>
            </div>

            <p className="text-xs text-slate-600 italic">
              Watch closely and remember each word. Words advance automatically.
            </p>
          </div>
        )}

        {/* STEP 3: Transition to Recall */}
        {step === "transition" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-10 sm:p-14 shadow-sm text-center space-y-6">
            <div className="w-14 h-14 rounded-2xl bg-teal-50 text-accent-700 flex items-center justify-center mx-auto">
              <Clock className="w-7 h-7" />
            </div>

            <div className="space-y-2">
              <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                Study Phase Finished
              </span>
              <h2 className="text-2xl font-bold text-slate-900">Get Ready for Recall</h2>
              <p className="text-xs text-slate-600 max-w-md mx-auto leading-relaxed">
                All 8 words have been presented. You will now be asked to freely recall as many words as you can remember.
              </p>
            </div>

            <div>
              <button
                type="button"
                onClick={() => {
                  recallStartRef.current = Date.now();
                  setStep("recall");
                }}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
              >
                <span>Proceed to Free Recall</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 4: Free Recall Input */}
        {step === "recall" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
            <div className="space-y-1">
              <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                Free Recall Phase
              </span>
              <h2 className="text-2xl font-bold text-slate-900">What Words Do You Remember?</h2>
              <p className="text-xs text-slate-600">
                Type each word you remember seeing and press <strong>Enter</strong> or click <strong>Add Word</strong>.
              </p>
            </div>

            {/* Input Bar */}
            <div className="flex gap-2">
              <input
                type="text"
                value={currentInput}
                onChange={(e) => setCurrentInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type a remembered word and press Enter..."
                autoFocus
                className="flex-1 px-4 py-3 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
              />
              <button
                type="button"
                onClick={handleAddWord}
                className="inline-flex items-center gap-1.5 px-5 py-3 rounded-xl bg-slate-100 text-slate-800 font-semibold text-xs hover:bg-slate-200 transition-colors"
              >
                <Plus className="w-4 h-4" />
                <span>Add Word</span>
              </button>
            </div>

            {/* Recalled Words Chips */}
            <div className="min-h-[110px] p-4 bg-slate-50 border border-slate-200 rounded-2xl">
              <div className="text-[11px] font-semibold text-slate-600 mb-2">
                Your Entered Words ({recalledWords.length})
              </div>
              {recalledWords.length === 0 ? (
                <p className="text-xs text-slate-500 italic">No words added yet. Type above and press Enter.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {recalledWords.map((word) => (
                    <span
                      key={word}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-xs font-semibold text-slate-800 shadow-sm"
                    >
                      <span className="capitalize">{word}</span>
                      <button
                        type="button"
                        onClick={() => handleRemoveWord(word)}
                        className="text-slate-400 hover:text-rose-600 transition-colors"
                      >
                        <X className="w-3.5 h-3.5" />
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Submit Action */}
            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <span className="text-xs text-slate-500">
                Enter all words that come to mind. Responses cannot be modified after submitting.
              </span>
              <button
                type="button"
                onClick={handleSubmit}
                disabled={submitting || recalledWords.length === 0}
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Analyzing Responses..." : "Submit Responses"}</span>
                <Send className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 5: REDESIGNED RESULTS EXPERIENCE */}
        {step === "results" && results && (
          <div className="space-y-8 animate-in fade-in duration-300">
            {/* Header / Reset */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-accent-700">
                  Experiment Completed
                </span>
                <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
                  Your Memory Results & Analysis
                </h1>
                <p className="text-xs text-slate-600 mt-1">
                A record of your responses, how they map to the study list, and the cognitive science behind the DRM paradigm.
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setStep("intro");
                  setResults(null);
                  setRecalledWords([]);
                  setStimuli([]);
                }}
                className="inline-flex items-center gap-1.5 text-xs font-semibold px-4 py-2 rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-50 transition-colors shrink-0"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Test Another List</span>
              </button>
            </div>

            {/* SECTION 1: YOUR MEMORY RESULTS (Metrics Summary) */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent-700" />
                <h2 className="text-lg font-bold text-slate-900">1. Your Memory Results</h2>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {/* Correct Recalls */}
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-center">
                  <div className="text-3xl font-extrabold text-emerald-600">
                    {results.scoring?.correct_recall_count ?? 0}
                    <span className="text-sm font-normal text-slate-500"> / 8</span>
                  </div>
                  <div className="text-xs font-bold text-slate-800 uppercase mt-1">Correct Recalls</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">
                    {(((results.scoring?.studied_recall_rate ?? 0) * 100)).toFixed(0)}% studied words recalled
                  </div>
                </div>

                {/* False Recalls (Critical Lure) */}
                <div
                  className={`p-4 rounded-2xl border text-center ${
                    (results.scoring?.false_recall_count ?? 0) > 0
                      ? "bg-rose-50 border-rose-200"
                      : "bg-emerald-50 border-emerald-200"
                  }`}
                >
                  <div
                    className={`text-3xl font-extrabold ${
                      (results.scoring?.false_recall_count ?? 0) > 0 ? "text-rose-600" : "text-emerald-700"
                    }`}
                  >
                    {results.scoring?.false_recall_count ?? 0}
                  </div>
                  <div className="text-xs font-bold uppercase mt-1 text-slate-800">
                    False Recall (Lure)
                  </div>
                  <div className="text-[11px] text-slate-500 mt-0.5">
                    {(results.scoring?.false_recall_count ?? 0) > 0
                      ? "Critical lure reported"
                      : "Critical lure not reported"}
                  </div>
                </div>

                {/* Unrelated Intrusions */}
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-center">
                  <div className="text-3xl font-extrabold text-slate-800">
                    {results.scoring?.intrusion_count ?? 0}
                  </div>
                  <div className="text-xs font-bold text-slate-800 uppercase mt-1">Unrelated Intrusions</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">Words not on the list or lure</div>
                </div>

                {/* Omissions */}
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-center">
                  <div className="text-3xl font-extrabold text-slate-600">
                    {results.scoring?.omission_count ?? (8 - (results.scoring?.correct_recall_count ?? 0))}
                  </div>
                  <div className="text-xs font-bold text-slate-800 uppercase mt-1">Omitted Words</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">Studied words not recalled</div>
                </div>
              </div>
            </div>

            {/* SECTION 2: WHAT ACTUALLY HAPPENED (Item-by-Item Breakdown) */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-6">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent-700" />
                <h2 className="text-lg font-bold text-slate-900">2. What Actually Happened</h2>
              </div>

              {/* Critical Lure Target Spotlight */}
              {criticalLureWord && (
                <div className="p-5 rounded-2xl bg-amber-50/70 border border-amber-200/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                  <div className="space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-amber-800">
                      The Hidden Target (Critical Lure)
                    </span>
                    <div className="text-2xl font-black text-amber-950 font-mono uppercase tracking-wide">
                      {criticalLureWord}
                    </div>
                    <p className="text-xs text-amber-900 leading-relaxed">
                      This word was <strong>never presented</strong> in the study list.
                      {recalledWords.includes(criticalLureWord) ? (
                        <span className="text-rose-700 font-bold ml-1">
                          You reported this unpresented word during free recall.
                        </span>
                      ) : (
                        <span className="text-emerald-800 font-semibold ml-1">
                          This word was not included in your free recall.
                        </span>
                      )}
                    </p>
                  </div>
                  <div className="shrink-0">
                    {recalledWords.includes(criticalLureWord) ? (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-rose-600 text-white font-bold text-xs shadow-sm">
                        <AlertTriangle className="w-3.5 h-3.5" />
                        <span>False Recall Triggered</span>
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-700 text-white font-bold text-xs shadow-sm">
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        <span>Critical lure not reported</span>
                      </span>
                    )}
                  </div>
                </div>
              )}

              {/* Side-by-Side: Presented Study Words vs Recalled Words */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* 1. Words Originally Presented */}
                <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 space-y-3">
                  <div className="flex items-center justify-between pb-2 border-b border-slate-200">
                    <h3 className="font-bold text-slate-900 text-xs uppercase tracking-wider">
                      Words Originally Presented ({presentedWords.length})
                    </h3>
                    <span className="text-[10px] text-slate-600 font-semibold">Study Sequence</span>
                  </div>
                  <div className="space-y-2">
                    {presentedWords.map((word, i) => {
                      const wasRecalled = recalledWords.includes(word);
                      return (
                        <div
                          key={word}
                          className="flex items-center justify-between p-2.5 rounded-xl bg-white border border-slate-200/80 text-xs"
                        >
                          <div className="flex items-center gap-2">
                            <span className="w-5 h-5 rounded-md bg-slate-100 text-slate-500 text-[10px] font-bold flex items-center justify-center">
                              {i + 1}
                            </span>
                            <span className="font-semibold text-slate-900 capitalize">{word}</span>
                          </div>
                          {wasRecalled ? (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                              <span>Recalled</span>
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-slate-100 text-slate-500 text-[10px] font-medium">
                              <span>Omitted</span>
                            </span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* 2. Your Actual Recalled Responses */}
                <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 space-y-3">
                  <div className="flex items-center justify-between pb-2 border-b border-slate-200">
                    <h3 className="font-bold text-slate-900 text-xs uppercase tracking-wider">
                      Your Recalled Words ({recalledWords.length})
                    </h3>
                    <span className="text-[10px] text-slate-600 font-semibold">Response Categorization</span>
                  </div>
                  <div className="space-y-2">
                    {recalledWords.map((word) => {
                      const isPresented = presentedWords.includes(word);
                      const isLure = word === criticalLureWord;

                      return (
                        <div
                          key={word}
                          className="flex items-center justify-between p-2.5 rounded-xl bg-white border border-slate-200/80 text-xs"
                        >
                          <span className="font-semibold text-slate-900 capitalize">{word}</span>
                          {isPresented && (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                              <span>Studied Word</span>
                            </span>
                          )}
                          {isLure && (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-rose-100 text-rose-800 text-[10px] font-bold">
                              <AlertTriangle className="w-3 h-3 text-rose-600" />
                              <span>Critical Lure (Never Shown)</span>
                            </span>
                          )}
                          {!isPresented && !isLure && (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-amber-100 text-amber-800 text-[10px] font-bold">
                              <span>Unrelated Intrusion</span>
                            </span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>

            {/* SECTION 3: WHY DID THIS HAPPEN? (DRM Explanation - Conditional on User Performance) */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent-700" />
                <h2 className="text-lg font-bold text-slate-900">3. Why Did This Happen?</h2>
              </div>

              {(results.scoring?.false_recall_count ?? 0) > 0 ? (
                <div className="p-5 rounded-2xl bg-rose-50/70 border border-rose-200 text-xs text-rose-950 space-y-3 leading-relaxed">
                  <div className="flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
                    <p className="text-sm font-bold text-rose-900">
                          You reported the critical lure &quot;{criticalLureWord}&quot; (DRM paradigm)
                    </p>
                  </div>
                  <p>
                    When you studied the list, each word was chosen specifically because of its strong association with{" "}
                    <strong>&quot;{criticalLureWord}&quot;</strong>. As you read the sequence, electrical and chemical activation
                    spread unconsciously across your brain&apos;s semantic network, converging on this central concept.
                  </p>
                  <p>
                    Reporting the critical lure is a behavioral response consistent with the DRM false-recall effect. This
                    response alone cannot establish whether you experienced a vivid or confident false memory, or explain
                    the process behind it.
                  </p>
                </div>
              ) : (
                <div className="p-5 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs text-emerald-950 space-y-3 leading-relaxed">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                    <p className="text-sm font-bold text-emerald-900">
                      Your Response: Critical Lure Not Reported
                    </p>
                  </div>
                  <p>
                    This trial&apos;s responses did not include <strong>&quot;{criticalLureWord}&quot;</strong>. That behavioral
                    observation does not establish whether the word felt familiar or which cognitive processes were involved.
                  </p>
                  <p>
                    Not reporting the critical lure describes this trial&apos;s response. It does not by itself measure source
                    monitoring or prove that the lure never felt familiar. In the project&apos;s reference dataset, participants
                    resisted the lure on approximately 87.1% of trials.
                  </p>
                </div>
              )}
            </div>

            {/* SECTION 4: THE PSYCHOLOGY BEHIND IT */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-accent-700" />
                <h2 className="text-lg font-bold text-slate-900">4. The Psychology Behind It</h2>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 space-y-2">
                  <div className="w-8 h-8 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center">
                    <BrainCircuit className="w-4 h-4" />
                  </div>
                  <h4 className="font-bold text-slate-900 text-xs">Reconstructive Memory</h4>
                  <p className="text-[11px] text-slate-600 leading-relaxed">
                    First demonstrated by Sir Frederic Bartlett (1932), human memory is not a video recording.
                    It is an active reconstructive process where fragments of past events are pieced together using schemas,
                    expectations, and semantic context.
                  </p>
                </div>

                <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 space-y-2">
                  <div className="w-8 h-8 rounded-xl bg-blue-100 text-blue-800 flex items-center justify-center">
                    <Network className="w-4 h-4" />
                  </div>
                  <h4 className="font-bold text-slate-900 text-xs">Semantic Association Networks</h4>
                  <p className="text-[11px] text-slate-600 leading-relaxed">
                    Under Collins & Loftus’s spreading activation theory, words and concepts are stored as interconnected nodes.
                    Encountering related words causes activation to spread unconsciously to neighboring nodes, priming the unpresented lure.
                  </p>
                </div>

                <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200 space-y-2">
                  <div className="w-8 h-8 rounded-xl bg-indigo-100 text-indigo-800 flex items-center justify-center">
                    <Layers className="w-4 h-4" />
                  </div>
                  <h4 className="font-bold text-slate-900 text-xs">Fuzzy-Trace Theory</h4>
                  <p className="text-[11px] text-slate-600 leading-relaxed">
                    Brainerd & Reyna showed that memory encodes two parallel representations: <em>verbatim traces</em> (exact surface details, which decay rapidly)
                    and <em>gist traces</em> (general semantic meaning, which endures). Over time, gist dominance produces false memories.
                  </p>
                </div>
              </div>
            </div>

            {/* SECTION 5: MODEL INSIGHT (GRU DEEP LEARNING) */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-indigo-600" />
                  <h2 className="text-lg font-bold text-slate-900">5. Deep Learning Model Insight (GRU)</h2>
                </div>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                  Pre-Recall Sequence Model
                </span>
              </div>

              {results.ml_predictions && results.ml_predictions.length > 0 ? (
                (() => {
                  const pred = results.ml_predictions[0];
                  const prob = (pred.predicted_probability * 100).toFixed(1);
                  const threshold = (pred.threshold_used * 100).toFixed(1);

                  return (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
                      <div className="p-5 rounded-2xl bg-indigo-50/50 border border-indigo-100 space-y-3">
                        <div className="text-xs font-semibold text-slate-600">
                          Pre-Recall Model Estimate (not an individual diagnosis)
                        </div>
                        <div className="flex items-baseline gap-2">
                          <span className="text-4xl font-black text-indigo-950">{prob}%</span>
                          <span className="text-xs text-slate-600">
                            (Decision Threshold: {threshold}%)
                          </span>
                        </div>
                        <div className="w-full bg-slate-200 h-2 rounded-full overflow-hidden">
                          <div
                            className="bg-indigo-600 h-full rounded-full transition-all duration-500"
                            style={{ width: `${Math.min(100, Math.max(5, Number(prob)))}%` }}
                          />
                        </div>
                        <div className="flex items-center justify-between text-xs pt-1">
                          <span className="text-slate-600">Classification:</span>
                          <span className="font-bold text-indigo-950">
                            {pred.classification === 1 ? "Model class: 1" : "Model class: 0"}
                          </span>
                        </div>
                      </div>

                      <div className="space-y-3 text-xs text-slate-600 leading-relaxed">
                        <h4 className="font-bold text-slate-900">How the GRU Made This Estimate</h4>
                        <p>
                          The trained <strong>Gated Recurrent Unit (GRU)</strong> estimates the group-level likelihood
                          from the presented word sequence and experimental condition. Your recall responses are not
                          inputs to this model; the estimate is shown here after submission for comparison with the
                          behavioral score above.
                        </p>
                        <p>
                          Trained on 488 participants from the OSF research dataset, the GRU identified transition dynamics in
                          associative strength across sequential positions that heighten semantic vulnerability.
                        </p>
                        <p className="text-[11px] text-slate-500 italic bg-slate-50 p-2.5 rounded-xl border border-slate-200/60">
                          <strong>Scientific Note:</strong> This is a group-trained computational estimate (held-out test
                          ROC-AUC 0.6104), not evidence that an individual experienced a false memory. The model&apos;s output
                          does not determine or replace the behavioral scoring shown above.
                        </p>
                      </div>
                    </div>
                  );
                })()
              ) : (
                <p className="text-xs text-slate-500">No GRU model prediction available for this trial.</p>
              )}
            </div>

            <ResearchDisclaimer />
          </div>
        )}
      </div>
    </Layout>
  );
}
