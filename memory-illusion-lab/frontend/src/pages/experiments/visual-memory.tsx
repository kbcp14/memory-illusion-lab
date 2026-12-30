import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Eye,
  ArrowRight,
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  Info,
  Clock,
  ShieldCheck,
  Send,
  Check,
  X,
  Layers,
  Brain,
  Image as ImageIcon,
} from "lucide-react";
import { Layout } from "../../components/Layout";
import { ResearchDisclaimer } from "../../components/ResearchDisclaimer";
import { ErrorState } from "../../components/ErrorState";
import { api } from "../../services/api";
import { Stimulus, SessionResponse, SessionResultsResponse } from "../../types/api";
import { getVisualItem } from "../../data/visualMemoryManifest";
import { calculateSDT, SDTMetrics } from "../../utils/signalDetection";

type Step = "intro" | "study" | "transition" | "test" | "results";

function shuffleItems<T>(items: T[]): T[] {
  const shuffled = [...items];
  for (let index = shuffled.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [shuffled[index], shuffled[swapIndex]] = [shuffled[swapIndex], shuffled[index]];
  }
  return shuffled;
}

export default function VisualMemoryExperimentPage() {
  const [step, setStep] = useState<Step>("intro");
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [presentedItems, setPresentedItems] = useState<Stimulus[]>([]);
  const [allTestItems, setAllTestItems] = useState<string[]>([]);
  const [selectedItems, setSelectedItems] = useState<Set<string>>(new Set());

  // Countdown timer for study phase
  const [studyTimeRemaining, setStudyTimeRemaining] = useState<number>(20);
  const [isStudyTimerActive, setIsStudyTimerActive] = useState<boolean>(false);

  const [submitting, setSubmitting] = useState(false);
  const [results, setResults] = useState<SessionResultsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Timer effect for study phase
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (step === "study" && isStudyTimerActive && studyTimeRemaining > 0) {
      interval = setInterval(() => {
        setStudyTimeRemaining((prev) => {
          if (prev <= 1) {
            setIsStudyTimerActive(false);
            setStep("transition");
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [step, isStudyTimerActive, studyTimeRemaining]);

  // Start Visual Session
  const handleStart = async () => {
    setError(null);
    setSubmitting(true);
    try {
      const sess = await api.startExperiment({
        experiment_type: "visual_memory",
      });
      setSession(sess);

      // Fetch both the study targets and this session's exact stored foils.
      const [stims, foils] = await Promise.all([
        api.getStimuli(sess.session_id),
        api.getVisualMemoryDistractors(sess.session_id),
      ]);
      setPresentedItems(stims);

      // Keep the displayed foil set identical to the set used by backend scoring.
      const presentedTexts = stims.map((s) => s.stimulus_text.toLowerCase());
      const distractorTexts = foils.map((s) => s.stimulus_text.toLowerCase());
      const combined = shuffleItems([...presentedTexts, ...distractorTexts]);
      setAllTestItems(combined);
      setSelectedItems(new Set());
      setResults(null);
      setStudyTimeRemaining(20);
      setIsStudyTimerActive(true);
      setStep("study");
    } catch (err: any) {
      console.error("Start visual error:", err);
      setError(err?.message || "Failed to start visual memory session.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleFinishStudyEarly = () => {
    setIsStudyTimerActive(false);
    setStep("transition");
  };

  const toggleSelect = (item: string) => {
    setSelectedItems((prev) => {
      const next = new Set(prev);
      if (next.has(item)) next.delete(item);
      else next.add(item);
      return next;
    });
  };

  const handleSubmit = async () => {
    if (!session) return;
    setSubmitting(true);
    setError(null);

    try {
      const payload = {
        responses: Array.from(selectedItems).map((item) => ({
          participant_response: item,
        })),
      };

      await api.submitVisualRecognitionResponses(session.session_id, payload);
      const res = await api.getResults(session.session_id);
      setResults(res);
      setStep("results");
    } catch (err: any) {
      console.error("Submit visual error:", err);
      setError(err?.message || "Failed to submit responses.");
    } finally {
      setSubmitting(false);
    }
  };

  // Signal Detection Calculations for Results
  const studiedIds = presentedItems.map((s) => s.stimulus_text.toLowerCase());
  const distractorIds = allTestItems
    .map((item) => item.toLowerCase())
    .filter((item) => !studiedIds.includes(item));

  const hits = studiedIds.filter((w) => selectedItems.has(w));
  const misses = studiedIds.filter((w) => !selectedItems.has(w));
  const falseAlarms = distractorIds.filter((w) => selectedItems.has(w));
  const correctRejections = distractorIds.filter((w) => !selectedItems.has(w));
  const recognitionAccuracy =
    (hits.length + correctRejections.length) / Math.max(1, studiedIds.length + distractorIds.length);

  const sdtMetrics: SDTMetrics = calculateSDT(
    hits.length,
    misses.length,
    falseAlarms.length,
    correctRejections.length
  );

  return (
    <Layout showSidebar={true} title="Visual Memory Test — Memory Illusion Lab">
      <div className="visual-memory-page max-w-6xl mx-auto space-y-8">
        {/* Navigation Bar */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-200">
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Lab Dashboard</span>
          </Link>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-teal-500 animate-pulse" />
            <span className="text-xs font-bold uppercase tracking-wider text-teal-800">
              Visual Recognition Paradigm
            </span>
          </div>
        </div>

        {error && <ErrorState title="Experiment Error" message={error} />}

        {/* STEP 1: Introduction */}
        {step === "intro" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-8">
            <div className="space-y-3">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
                <Eye className="w-3.5 h-3.5" />
                <span>Experiment 2: Visual Recognition Memory</span>
              </div>
              <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                Can You Distinguish Familiar Images From New Ones?
              </h1>
              <p className="text-slate-600 text-sm leading-relaxed max-w-2xl">
                Visual memory can involve <strong>recollection</strong> (retrieval of contextual details) and
                <strong> familiarity</strong> (a sense that an object has been encountered before). You will study a
                gallery of images, then decide which appeared earlier. Your responses describe this task and do not
                prove any particular memory experience.
              </p>
            </div>

            {/* Steps Guide */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-100 text-teal-800 font-bold text-xs flex items-center justify-center">
                  1
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Study Phase</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Carefully examine a grid of 15 distinct visual objects. You will have 20 seconds to memorize their features.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-100 text-teal-800 font-bold text-xs flex items-center justify-center">
                  2
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Recognition Test</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Review a randomized gallery mixing original target images with 10 unseen distractor foils. Select the ones you saw.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-teal-100 text-teal-800 font-bold text-xs flex items-center justify-center">
                  3
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Signal Detection ($d&apos;$)</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Review hits, misses, false alarms and correct rejections, alongside sensitivity ($d&apos;$) and response criterion ($c$).
                </p>
              </div>
            </div>

            {/* Scientific Distinction Note */}
            <div className="p-4 rounded-2xl bg-teal-50/50 border border-teal-200/60 flex items-start gap-3">
              <Info className="w-4 h-4 text-teal-700 mt-0.5 flex-shrink-0" />
              <div className="text-xs text-teal-900 leading-relaxed">
                <strong>Picture Superiority Effect:</strong> Humans generally recognize images with far greater fidelity
                than abstract text words because pictures activate both visual and verbal dual codes (Paivio, 1971).
                However, perceptual familiarity can still induce false alarms for semantically or visually related foils.
              </div>
            </div>

            <div className="pt-2 flex items-center justify-between border-t border-slate-100">
              <span className="text-xs text-slate-500">Takes approximately 60 seconds</span>
              <button
                type="button"
                onClick={handleStart}
                disabled={submitting}
                className="inline-flex items-center gap-2 px-7 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Preparing Experiment..." : "Begin Visual Experiment"}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: Study Phase */}
        {step === "study" && presentedItems.length > 0 && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
                  Visual Encoding Phase
                </span>
                <h2 className="text-2xl font-bold text-slate-900">
                  Study These {presentedItems.length} Images Carefully
                </h2>
                <p className="text-xs text-slate-600">
                  Memorize the visual appearance of each item. You will be tested on recognizing them shortly.
                </p>
              </div>

              {/* Countdown Timer Badge */}
              <div className="flex items-center gap-3 bg-slate-50 border border-slate-200 px-4 py-2 rounded-2xl flex-shrink-0 self-start sm:self-auto">
                <Clock className="w-4 h-4 text-teal-600" />
                <div className="text-right">
                  <span className="text-xs text-slate-500 block leading-tight">Time remaining</span>
                  <span className="text-base font-extrabold text-slate-900 tabular-nums">
                    00:{studyTimeRemaining.toString().padStart(2, "0")}
                  </span>
                </div>
              </div>
            </div>

            <div
              className="visual-study-progress"
              role="progressbar"
              aria-label="Study time progress"
              aria-valuemin={0}
              aria-valuemax={20}
              aria-valuenow={20 - studyTimeRemaining}
            >
              <div style={{ width: `${((20 - studyTimeRemaining) / 20) * 100}%` }} />
            </div>

            {/* Visual Image Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 sm:gap-4 py-2">
              {presentedItems.map((item, index) => {
                const visual = getVisualItem(item.stimulus_text);
                return (
                  <div
                    key={item.id || index}
                    className="group relative flex flex-col items-center justify-center p-3 sm:p-4 rounded-2xl bg-slate-50 border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.02)] hover:border-teal-300 hover:bg-teal-50/20 transition-all duration-200"
                  >
                    <div className="visual-image-frame w-20 h-20 sm:w-24 sm:h-24 flex items-center justify-center">
                      <img
                        src={visual.path}
                        alt={`${visual.label} illustration`}
                        className="w-full h-full object-contain drop-shadow-sm transition-transform duration-200 group-hover:scale-105"
                        loading="eager"
                      />
                    </div>
                    <span className="mt-2 text-[11px] font-bold text-slate-700 tracking-wide">
                      {visual.label}
                    </span>
                    <span className="absolute top-1.5 left-2 text-[10px] font-semibold text-slate-400">
                      #{index + 1}
                    </span>
                  </div>
                );
              })}
            </div>

            <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <span className="text-xs text-slate-500 italic">
                Do not take notes or screenshots. Rely exclusively on your perceptual memory.
              </span>
              <button
                type="button"
                onClick={handleFinishStudyEarly}
                className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
              >
                <span>I&apos;m Ready for Recognition Test</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: Transition */}
        {step === "transition" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-8 sm:p-12 shadow-sm text-center space-y-6">
            <div className="w-16 h-16 rounded-3xl bg-teal-50 border border-teal-200 text-teal-700 flex items-center justify-center mx-auto">
              <Layers className="w-8 h-8" />
            </div>
            <div className="space-y-2 max-w-md mx-auto">
              <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
                Encoding Complete
              </span>
              <h2 className="text-2xl font-bold text-slate-900">
                Ready for the Visual Recognition Test?
              </h2>
              <p className="text-xs text-slate-600 leading-relaxed">
                The {presentedItems.length} studied images are now hidden. You will see{" "}
                <strong>{allTestItems.length} images</strong> mixed with new distractors. Select every image you remember seeing.
              </p>
            </div>
            <div className="pt-4">
              <button
                type="button"
                onClick={() => setStep("test")}
                className="inline-flex items-center gap-2 px-8 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
              >
                <span>Start Recognition Test</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 4: Recognition Test */}
        {step === "test" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
                  Recognition Decision Phase
                </span>
                <h2 className="text-2xl font-bold text-slate-900">
                  Which Objects Appeared in the Study List?
                </h2>
                <p className="text-xs text-slate-600">
                  Click on an image to mark it as &quot;Recognized&quot;. Unselected images will be recorded as &quot;Rejected&quot;.
                </p>
              </div>

              {/* Selection Counter */}
              <div className="flex items-center gap-2.5 bg-slate-50 border border-slate-200 px-4 py-2 rounded-2xl flex-shrink-0 self-start sm:self-auto">
                <CheckCircle2 className="w-4 h-4 text-teal-600" />
                <span className="text-xs font-bold text-slate-800">
                  Selected {selectedItems.size} of {allTestItems.length}
                </span>
              </div>
            </div>

            {/* Interactive Image Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 sm:gap-4 py-2">
              {allTestItems.map((item) => {
                const visual = getVisualItem(item);
                const isSelected = selectedItems.has(item);
                return (
                  <button
                    key={item}
                    type="button"
                    onClick={() => toggleSelect(item)}
                    aria-pressed={isSelected}
                    aria-label={`Image of ${visual.label}, ${isSelected ? "selected" : "not selected"}`}
                    className={`group relative flex flex-col items-center justify-center p-3 sm:p-4 rounded-2xl border transition-all duration-200 text-left ${
                      isSelected
                        ? "bg-teal-50/60 border-teal-500 shadow-sm ring-2 ring-teal-500/30"
                        : "bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50/60"
                    }`}
                  >
                    {/* Selection Indicator Badge */}
                    <div
                      className={`absolute top-2 right-2 w-5 h-5 rounded-lg flex items-center justify-center transition-all ${
                        isSelected
                          ? "bg-teal-600 text-white"
                          : "border border-slate-300 bg-white group-hover:border-slate-400"
                      }`}
                    >
                      {isSelected && <Check className="w-3.5 h-3.5 stroke-[3]" />}
                    </div>

                    <div className="visual-image-frame w-20 h-20 sm:w-24 sm:h-24 flex items-center justify-center">
                      <img
                        src={visual.path}
                        alt={`${visual.label} illustration`}
                        className={`w-full h-full object-contain transition-transform duration-200 ${
                          isSelected ? "scale-105" : "group-hover:scale-105"
                        }`}
                        loading="eager"
                      />
                    </div>
                    <span
                      className={`mt-2 text-[11px] font-bold tracking-wide transition-colors ${
                        isSelected ? "text-teal-900" : "text-slate-700"
                      }`}
                    >
                      {visual.label}
                    </span>
                  </button>
                );
              })}
            </div>

            <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <span className="text-xs text-slate-500">
                {presentedItems.length} studied images &bull; {distractorIds.length} new images
              </span>
              <button
                type="button"
                onClick={handleSubmit}
                disabled={submitting}
                className="inline-flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Analyzing Responses..." : "Submit Recognition Decisions"}</span>
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 5: Results View */}
        {step === "results" && results && (
          <div className="space-y-8">
            {/* Header Card */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="space-y-1">
                  <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-50 border border-teal-200 text-teal-800 text-xs font-semibold">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Visual Recognition Results</span>
                  </div>
                  <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                    Recognition Results
                  </h1>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handleStart}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-100 text-slate-700 hover:bg-slate-200 text-xs font-semibold transition-colors"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Retake Test</span>
                  </button>
                </div>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed max-w-2xl">
                A hit means a studied image was selected; a miss means it was not. A false alarm is selecting a new
                image, and a correct rejection is leaving a new image unselected. These task responses do not prove
                whether a specific image was consciously remembered.
              </p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: "Hits", value: hits.length, total: studiedIds.length, note: "Studied images selected" },
                { label: "Misses", value: misses.length, total: studiedIds.length, note: "Studied images not selected" },
                { label: "False alarms", value: falseAlarms.length, total: distractorIds.length, note: "New images selected" },
                { label: "Correct rejections", value: correctRejections.length, total: distractorIds.length, note: "New images left unselected" },
              ].map((metric) => (
                <div key={metric.label} className="vm-metric-card">
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{metric.label}</span>
                  <div className="text-3xl font-bold text-slate-900">
                    {metric.value}<span className="text-sm font-normal text-slate-500"> / {metric.total}</span>
                  </div>
                  <p className="text-[11px] text-slate-600">{metric.note}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="vm-summary-card">
                <span className="vm-summary-label">Overall recognition accuracy</span>
                <strong>{(recognitionAccuracy * 100).toFixed(1)}%</strong>
                <p>Correct selections and rejections across all {allTestItems.length} images.</p>
              </div>
              <div className="vm-summary-card">
                <span className="vm-summary-label">Sensitivity (d&apos;)</span>
                <strong>{sdtMetrics.dPrime > 0 ? `+${sdtMetrics.dPrime}` : sdtMetrics.dPrime}</strong>
                <p>How well responses separated studied images from new ones.</p>
              </div>
              <div className="vm-summary-card">
                <span className="vm-summary-label">Response criterion (c)</span>
                <strong>{sdtMetrics.criterion > 0 ? `+${sdtMetrics.criterion}` : sdtMetrics.criterion}</strong>
                <p>Positive values indicate a more conservative “yes”; negative values a more liberal one.</p>
              </div>
            </div>

            {/* Item-by-Item Visual Gallery */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-8">
              <div>
                <h3 className="text-xl font-bold text-slate-900">
                  Item-by-Item Recognition Breakdown
                </h3>
                <p className="text-xs text-slate-600 mt-1">
                  Inspect exactly how your perceptual decisions mapped to original targets versus unseen distractor foils.
                </p>
              </div>

              {/* 1. Correctly Recognized (Hits) */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-emerald-500" />
                    <h4 className="font-bold text-slate-900 text-sm">
                      Correctly Recognized Target Images (Hits: {hits.length})
                    </h4>
                  </div>
                  <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200">
                    True Positives
                  </span>
                </div>
                {hits.length === 0 ? (
                  <p className="text-xs text-slate-500 italic p-4 bg-slate-50 rounded-2xl">
                    No target images were recognized.
                  </p>
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                    {hits.map((id) => {
                      const visual = getVisualItem(id);
                      return (
                        <div
                          key={id}
                          className="flex flex-col items-center justify-center p-3 rounded-2xl bg-emerald-50/30 border border-emerald-200"
                        >
                          <img src={visual.path} alt={`${visual.label} illustration`} className="w-14 h-14 object-contain" />
                          <span className="mt-1.5 text-[11px] font-bold text-slate-800">{visual.label}</span>
                          <span className="text-[10px] text-emerald-700 font-semibold flex items-center gap-0.5 mt-0.5">
                            <Check className="w-3 h-3" /> Hit
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              {/* 2. Missed Targets */}
              <div className="space-y-3 pt-4 border-t border-slate-100">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-amber-500" />
                    <h4 className="font-bold text-slate-900 text-sm">
                      Missed Target Images (Omissions: {misses.length})
                    </h4>
                  </div>
                  <span className="text-xs font-semibold text-amber-700 bg-amber-50 px-2.5 py-0.5 rounded-full border border-amber-200">
                    False Negatives
                  </span>
                </div>
                {misses.length === 0 ? (
                  <p className="text-xs text-slate-500 italic p-4 bg-slate-50 rounded-2xl">
                    No studied images were selected on this recognition test.
                  </p>
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                    {misses.map((id) => {
                      const visual = getVisualItem(id);
                      return (
                        <div
                          key={id}
                          className="flex flex-col items-center justify-center p-3 rounded-2xl bg-amber-50/30 border border-amber-200"
                        >
                          <img src={visual.path} alt={`${visual.label} illustration`} className="w-14 h-14 object-contain opacity-75" />
                          <span className="mt-1.5 text-[11px] font-bold text-slate-800">{visual.label}</span>
                          <span className="text-[10px] text-amber-700 font-semibold flex items-center gap-0.5 mt-0.5">
                            <X className="w-3 h-3" /> Missed
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              {/* 3. False Alarms */}
              <div className="space-y-3 pt-4 border-t border-slate-100">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-rose-500" />
                    <h4 className="font-bold text-slate-900 text-sm">
                      Visual False Alarms (Foil Intrusions: {falseAlarms.length})
                    </h4>
                  </div>
                  <span className="text-xs font-semibold text-rose-700 bg-rose-50 px-2.5 py-0.5 rounded-full border border-rose-200">
                    False Positives
                  </span>
                </div>
                {falseAlarms.length === 0 ? (
                  <p className="text-xs text-slate-500 italic p-4 bg-slate-50 rounded-2xl">
                    No new images were selected on this recognition test.
                  </p>
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                    {falseAlarms.map((id) => {
                      const visual = getVisualItem(id);
                      return (
                        <div
                          key={id}
                          className="flex flex-col items-center justify-center p-3 rounded-2xl bg-rose-50/40 border border-rose-300"
                        >
                          <img src={visual.path} alt={`${visual.label} illustration`} className="w-14 h-14 object-contain" />
                          <span className="mt-1.5 text-[11px] font-bold text-slate-800">{visual.label}</span>
                          <span className="text-[10px] text-rose-700 font-semibold flex items-center gap-0.5 mt-0.5">
                            <AlertTriangle className="w-3 h-3" /> False Alarm
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              {/* 4. Correctly Rejected Foils */}
              <div className="space-y-3 pt-4 border-t border-slate-100">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-slate-400" />
                    <h4 className="font-bold text-slate-900 text-sm">
                      Correctly Rejected Distractor Foils ({correctRejections.length} of {distractorIds.length})
                    </h4>
                  </div>
                  <span className="text-xs font-semibold text-slate-600 bg-slate-100 px-2.5 py-0.5 rounded-full">
                    True Negatives
                  </span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                  {correctRejections.map((id) => {
                    const visual = getVisualItem(id);
                    return (
                      <div
                        key={id}
                        className="flex flex-col items-center justify-center p-3 rounded-2xl bg-slate-50 border border-slate-200/80"
                      >
                        <img src={visual.path} alt={`${visual.label} illustration`} className="w-14 h-14 object-contain opacity-60" />
                        <span className="mt-1.5 text-[11px] font-medium text-slate-600">{visual.label}</span>
                        <span className="text-[10px] text-slate-400 font-medium mt-0.5">Rejected</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Cognitive Psychology Explanations */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-sm space-y-3">
                <div className="w-9 h-9 rounded-xl bg-teal-50 border border-teal-200 text-teal-700 flex items-center justify-center">
                  <Brain className="w-5 h-5" />
                </div>
                <h4 className="font-bold text-slate-900 text-base">
                  Dual-Process Theory: Recollection vs. Familiarity
                </h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  In recognition memory, <strong>familiarity</strong> is a fast, graded signal of perceptual fluency—giving
                  the sensation of having encountered an item without spatial or contextual details. In contrast,{" "}
                  <strong>recollection</strong> requires the hippocampus to bind specific episodic details (such as where
                  an item was located on the screen or what you thought when viewing it). One account proposes that a false
                  alarm can occur when familiarity is strong without supporting contextual details (Yonelinas, 2002).
                </p>
              </div>

              <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-sm space-y-3">
                <div className="w-9 h-9 rounded-xl bg-teal-50 border border-teal-200 text-teal-700 flex items-center justify-center">
                  <ImageIcon className="w-5 h-5" />
                </div>
                <h4 className="font-bold text-slate-900 text-base">
                  Picture Superiority &amp; Perceptual Confusion
                </h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Visual images benefit from dual-coding: your brain stores both an acoustic verbal label and rich visual
                  features. When new distractor images share categories (such as household objects or nature) or visual
                  features with studied items, that overlap may contribute to selecting a new image. A selection alone does
                  not establish the participant&apos;s subjective memory experience.
                </p>
              </div>
            </div>

            {/* Scientific Method & GRU Decoupling Disclaimer */}
            <div className="p-6 rounded-3xl bg-slate-50 border border-slate-200 space-y-2">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-800">
                <ShieldCheck className="w-4 h-4 text-teal-600" />
                <span>Methodological Independence &amp; Model Decoupling</span>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                This visual recognition experiment uses standard Signal Detection Theory ($d&apos;$, $c$) and empirical
                behavioural scoring. Because the platform&apos;s deep learning GRU model is trained exclusively on sequential
                word lists from the Deese–Roediger–McDermott (DRM) paradigm, it is strictly withheld here to avoid
                invalid scientific extrapolation.
              </p>
            </div>

            {/* Bottom Actions */}
            <div className="pt-4 flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-slate-200">
              <Link
                href="/experiments/memory-delay"
                className="inline-flex items-center gap-2 text-xs font-semibold text-teal-700 hover:text-teal-900 transition-colors"
              >
                <span>Continue to Experiment 3: Spatial Memory</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                href="/dashboard"
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
              >
                <span>Return to Dashboard</span>
              </Link>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
