import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import {
  Grid,
  Clock,
  ArrowRight,
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  Info,
  Send,
  Hourglass,
  Layers,
  Brain,
  ShieldCheck,
  Compass,
  Check,
  X,
  RefreshCw,
  Move,
} from "lucide-react";
import { Layout } from "../../components/Layout";
import { ErrorState } from "../../components/ErrorState";
import { api } from "../../services/api";
import { SessionResponse, SessionResultsResponse } from "../../types/api";
import { SPATIAL_OBJECTS, SpatialObjectItem, getSpatialObject } from "../../data/spatialMemoryManifest";

type Step = "intro" | "study" | "distraction" | "recall" | "results";

interface TargetPlacement {
  object: SpatialObjectItem;
  cellIndex: number; // 0..15
}

interface MathProblem {
  num1: number;
  num2: number;
  op: "+" | "-";
  answer: number;
}

function generateMathProblem(): MathProblem {
  const op = Math.random() > 0.5 ? "+" : "-";
  if (op === "+") {
    const num1 = Math.floor(Math.random() * 20) + 5;
    const num2 = Math.floor(Math.random() * 20) + 5;
    return { num1, num2, op, answer: num1 + num2 };
  } else {
    const num1 = Math.floor(Math.random() * 30) + 15;
    const num2 = Math.floor(Math.random() * 15) + 3;
    return { num1, num2, op, answer: num1 - num2 };
  }
}

export default function SpatialMemoryExperimentPage() {
  const [step, setStep] = useState<Step>("intro");
  const [session, setSession] = useState<SessionResponse | null>(null);

  // Target spatial placements (ground truth)
  const [targets, setTargets] = useState<TargetPlacement[]>([]);

  // User placements in recall phase: map of cellIndex -> objectId
  const [userGrid, setUserGrid] = useState<Record<number, string>>({});
  // Currently selected object from tray to place on grid
  const [selectedTrayObject, setSelectedTrayObject] = useState<string | null>(null);

  // Study timer (20s)
  const [studyTimeRemaining, setStudyTimeRemaining] = useState<number>(20);
  const [isStudyTimerActive, setIsStudyTimerActive] = useState<boolean>(false);

  // Distraction phase state (15s arithmetic task)
  const [distractionTime, setDistractionTime] = useState<number>(15);
  const [isDistractionActive, setIsDistractionActive] = useState<boolean>(false);
  const [mathProblem, setMathProblem] = useState<MathProblem>(generateMathProblem());
  const [mathInput, setMathInput] = useState<string>("");
  const [mathSolvedCount, setMathSolvedCount] = useState<number>(0);
  const mathInputRef = useRef<HTMLInputElement>(null);

  const [submitting, setSubmitting] = useState(false);
  const [results, setResults] = useState<SessionResultsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Study Timer
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (step === "study" && isStudyTimerActive && studyTimeRemaining > 0) {
      timer = setInterval(() => {
        setStudyTimeRemaining((t) => {
          if (t <= 1) {
            setIsStudyTimerActive(false);
            startDistraction();
            return 0;
          }
          return t - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [step, isStudyTimerActive, studyTimeRemaining]);

  // Distraction Timer
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (step === "distraction" && isDistractionActive && distractionTime > 0) {
      timer = setInterval(() => {
        setDistractionTime((t) => {
          if (t <= 1) {
            setIsDistractionActive(false);
            setStep("recall");
            return 0;
          }
          return t - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [step, isDistractionActive, distractionTime]);

  // Auto-focus math input during distraction
  useEffect(() => {
    if (step === "distraction") {
      mathInputRef.current?.focus();
    }
  }, [step, mathProblem]);

  // Start experiment session
  const handleStart = async () => {
    setError(null);
    setSubmitting(true);
    try {
      const sess = await api.startExperiment({
        experiment_type: "memory_delay",
        study_condition: "wake",
        retention_interval: "immediate",
      });
      setSession(sess);
      const stimuli = await api.getStimuli(sess.session_id);
      const generatedTargets: TargetPlacement[] = stimuli
        .filter((stimulus) => stimulus.stimulus_type === "spatial_object")
        .map((stimulus) => {
          const object = getSpatialObject(stimulus.stimulus_text);
          if (!object) throw new Error(`Missing spatial illustration for ${stimulus.stimulus_text}.`);
          return { object, cellIndex: stimulus.presentation_order - 1 };
        });
      if (generatedTargets.length !== SPATIAL_OBJECTS.length ||
          new Set(generatedTargets.map((target) => target.cellIndex)).size !== SPATIAL_OBJECTS.length ||
          generatedTargets.some((target) => target.cellIndex < 0 || target.cellIndex > 15)) {
        throw new Error("The spatial layout could not be loaded. Please try again.");
      }

      setTargets(generatedTargets);
      setUserGrid({});
      setSelectedTrayObject(null);
      setStudyTimeRemaining(20);
      setIsStudyTimerActive(true);
      setStep("study");
    } catch (err: any) {
      console.error("Start spatial experiment error:", err);
      setError(err?.message || "Failed to start spatial memory experiment.");
    } finally {
      setSubmitting(false);
    }
  };

  const startDistraction = () => {
    setIsStudyTimerActive(false);
    setDistractionTime(15);
    setMathProblem(generateMathProblem());
    setMathInput("");
    setMathSolvedCount(0);
    setIsDistractionActive(true);
    setStep("distraction");
  };

  const handleMathSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const val = parseInt(mathInput.trim(), 10);
    if (!isNaN(val) && val === mathProblem.answer) {
      setMathSolvedCount((c) => c + 1);
    }
    setMathInput("");
    setMathProblem(generateMathProblem());
  };

  // Tray and Grid interaction handlers
  const handleTrayObjectClick = (objId: string) => {
    // If clicking already selected object, deselect
    if (selectedTrayObject === objId) {
      setSelectedTrayObject(null);
    } else {
      setSelectedTrayObject(objId);
    }
  };

  const handleCellClick = (cellIndex: number) => {
    // If cell already has an object and no tray object selected, pick it back up to tray
    if (userGrid[cellIndex] && !selectedTrayObject) {
      setUserGrid((prev) => {
        const next = { ...prev };
        delete next[cellIndex];
        return next;
      });
      return;
    }

    // If a tray object is selected, place it in cell (or replace)
    if (selectedTrayObject) {
      setUserGrid((prev) => {
        const next = { ...prev };
        // If the object was already placed somewhere else, remove it from that cell
        Object.keys(next).forEach((k) => {
          if (next[parseInt(k, 10)] === selectedTrayObject) {
            delete next[parseInt(k, 10)];
          }
        });
        next[cellIndex] = selectedTrayObject;
        return next;
      });
      setSelectedTrayObject(null);
    }
  };

  const handleRemoveFromCell = (cellIndex: number, e: React.MouseEvent) => {
    e.stopPropagation();
    setUserGrid((prev) => {
      const next = { ...prev };
      delete next[cellIndex];
      return next;
    });
  };

  const handleSubmit = async () => {
    if (!session) return;
    setSubmitting(true);
    setError(null);

    try {
      // Build response payload: objectId@cellIndex
      const responses = Object.entries(userGrid).map(([cell, objId]) => ({
        participant_response: `${objId}@${cell}`,
      }));

      await api.submitResponses(session.session_id, {
        responses: responses.length > 0 ? responses : [{ participant_response: "none" }],
      });

      const res = await api.getResults(session.session_id);
      setResults(res);
      setStep("results");
    } catch (err: any) {
      console.error("Submit spatial error:", err);
      setError(err?.message || "Failed to submit spatial reconstruction.");
    } finally {
      setSubmitting(false);
    }
  };

  // Performance calculations
  const targetMap: Record<string, number> = {};
  targets.forEach((t) => {
    targetMap[t.object.id] = t.cellIndex;
  });

  const placedObjectIds = new Set(Object.values(userGrid));
  let exactMatches = 0;
  let totalDistanceError = 0;
  const placementEvaluations: {
    object: SpatialObjectItem;
    targetCell: number;
    placedCell?: number;
    isExact: boolean;
    distance: number;
  }[] = [];

  targets.forEach((t) => {
    // Find where user placed this object
    const placedCellStr = Object.keys(userGrid).find((k) => userGrid[parseInt(k, 10)] === t.object.id);
    const placedCell = placedCellStr !== undefined ? parseInt(placedCellStr, 10) : undefined;

    if (placedCell !== undefined) {
      const isExact = placedCell === t.cellIndex;
      if (isExact) exactMatches++;

      // Euclidean distance in 4x4 grid units
      const tr = Math.floor(t.cellIndex / 4);
      const tc = t.cellIndex % 4;
      const pr = Math.floor(placedCell / 4);
      const pc = placedCell % 4;
      const dist = Math.sqrt(Math.pow(tr - pr, 2) + Math.pow(tc - pc, 2));
      totalDistanceError += dist;

      placementEvaluations.push({
        object: t.object,
        targetCell: t.cellIndex,
        placedCell,
        isExact,
        distance: Number(dist.toFixed(2)),
      });
    } else {
      placementEvaluations.push({
        object: t.object,
        targetCell: t.cellIndex,
        isExact: false,
        distance: 4.0, // Default penalty for omission
      });
    }
  });

  const spatialAccuracyRate = targets.length > 0 ? (exactMatches / targets.length) * 100 : 0;
  const recognitionRate = targets.length > 0 ? (placedObjectIds.size / targets.length) * 100 : 0;
  const avgDistance =
    placedObjectIds.size > 0 ? (totalDistanceError / placedObjectIds.size).toFixed(2) : "0.00";
  const spatialScoring = results?.scoring;
  const scoredTargets = spatialScoring?.spatial_total_targets ?? targets.length;
  const scoredCorrect = spatialScoring?.spatial_correct_location_count ?? exactMatches;
  const scoredMisplaced = spatialScoring?.spatial_misplaced_count ?? placementEvaluations.filter((ev) => ev.placedCell !== undefined && !ev.isExact).length;
  const scoredMissing = spatialScoring?.spatial_missing_count ?? placementEvaluations.filter((ev) => ev.placedCell === undefined).length;
  const scoredAccuracy = spatialScoring?.spatial_accuracy_rate ?? (targets.length ? exactMatches / targets.length : 0);
  const scoredDistance = spatialScoring?.average_displacement_distance ?? Number(avgDistance);

  return (
    <Layout showSidebar={true} title="Spatial Memory & Retention — Memory Illusion Lab">
      <div className="spatial-memory-page max-w-4xl mx-auto space-y-8">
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
            <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse" />
            <span className="text-xs font-bold uppercase tracking-wider text-indigo-800">
              Spatial Cognitive Mapping
            </span>
          </div>
        </div>

        {error && <ErrorState title="Experiment Error" message={error} />}

        {/* STEP 1: Introduction */}
        {step === "intro" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-8">
            <div className="space-y-3">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-800 text-xs font-semibold">
                <Compass className="w-3.5 h-3.5" />
                <span>Experiment 3: Spatial Memory &amp; Retention</span>
              </div>
              <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                How Accurately Can You Reconstruct Spatial Locations?
              </h1>
              <p className="text-slate-600 text-sm leading-relaxed max-w-2xl">
                You will see eight objects in a 4 &times; 4 grid for 20 seconds. Try to remember both which objects
                appear and where each one sits. After a 15-second arithmetic task, the objects will return in a bank
                beside an empty grid. Select an object, then select the cell where you remember seeing it. You can
                leave objects unplaced and submit when you are ready.
              </p>
            </div>

            {/* Steps Guide */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-indigo-100 text-indigo-800 font-bold text-xs flex items-center justify-center">
                  1
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Spatial Encoding</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Study 8 objects placed across a 4 &times; 4 grid for 20 seconds. Memorize both the objects and their exact cell coordinates.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-indigo-100 text-indigo-800 font-bold text-xs flex items-center justify-center">
                  2
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Rehearsal Distraction</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Answer arithmetic questions for 15 seconds. The object layout will not be visible during this pause.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-100 space-y-2">
                <div className="w-7 h-7 rounded-lg bg-indigo-100 text-indigo-800 font-bold text-xs flex items-center justify-center">
                  3
                </div>
                <h4 className="font-bold text-slate-900 text-sm">Spatial Reconstruction</h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Place each object back onto the empty grid. Measure exact coordinate accuracy and spatial distance displacement.
                </p>
              </div>
            </div>

            {/* Scientific Distinction Note */}
            <div className="p-4 rounded-2xl bg-indigo-50/50 border border-indigo-200/60 flex items-start gap-3">
              <Info className="w-4 h-4 text-indigo-700 mt-0.5 flex-shrink-0" />
              <div className="text-xs text-indigo-900 leading-relaxed">
                <strong>About the sequence:</strong> The arithmetic task provides a brief delay between viewing and
                reconstruction. This short task does not test long-term sleep or wake consolidation.
              </div>
            </div>

            <div className="pt-2 flex items-center justify-between border-t border-slate-100">
              <span className="text-xs text-slate-500">Takes approximately 60–90 seconds</span>
              <button
                type="button"
                onClick={handleStart}
                disabled={submitting}
                className="inline-flex items-center gap-2 px-7 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Preparing Spatial Grid..." : "Begin Spatial Experiment"}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: Study Phase */}
        {step === "study" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                  Spatial Encoding Phase
                </span>
                <h2 className="text-2xl font-bold text-slate-900">
                  Memorize the 4 &times; 4 Object Positions
                </h2>
                <p className="text-xs text-slate-600">
                  Pay close attention to where each of the 8 objects is located. The grid will be hidden during distraction.
                </p>
              </div>

              {/* Countdown Timer Badge */}
              <div className="flex items-center gap-3 bg-slate-50 border border-slate-200 px-4 py-2 rounded-2xl flex-shrink-0 self-start sm:self-auto">
                <Clock className="w-4 h-4 text-indigo-600" />
                <div className="text-right">
                  <span className="text-xs text-slate-500 block leading-tight">Time remaining</span>
                  <span className="text-base font-extrabold text-slate-900 tabular-nums">
                    00:{studyTimeRemaining.toString().padStart(2, "0")}
                  </span>
                </div>
              </div>
            </div>
            <div className="spatial-progress" role="progressbar" aria-label="Study time remaining" aria-valuemin={0} aria-valuemax={20} aria-valuenow={studyTimeRemaining}>
              <div style={{ width: `${(studyTimeRemaining / 20) * 100}%` }} />
            </div>

            {/* 4x4 Grid Display */}
            <div className="max-w-md mx-auto aspect-square p-3 sm:p-4 rounded-3xl bg-slate-100/80 border border-slate-200 shadow-inner">
              <div className="grid grid-cols-4 gap-2.5 sm:gap-3 h-full">
                {Array.from({ length: 16 }, (_, idx) => {
                  const target = targets.find((t) => t.cellIndex === idx);
                  const row = Math.floor(idx / 4) + 1;
                  const col = (idx % 4) + 1;
                  return (
                    <div
                      key={idx}
                      className={`relative rounded-2xl flex flex-col items-center justify-center p-2 transition-all ${
                        target
                          ? "bg-white border-2 border-indigo-400 shadow-sm"
                          : "bg-white/50 border border-slate-200/60"
                      }`}
                    >
                      {target && (
                        <>
                          <div className="w-10 h-10 sm:w-14 sm:h-14 flex items-center justify-center">
                            <img
                              src={target.object.path}
                              alt={target.object.name}
                              className="w-full h-full object-contain drop-shadow-sm"
                            />
                          </div>
                          <span className="mt-1 text-[10px] sm:text-[11px] font-bold text-slate-800">
                            {target.object.name}
                          </span>
                        </>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <span className="text-xs text-slate-500 italic">
                Form a mental spatial map connecting the objects to their row and column coordinates.
              </span>
              <button
                type="button"
                onClick={startDistraction}
                className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm"
              >
                <span>I&apos;ve Memorized the Layout</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: Distraction Phase */}
        {step === "distraction" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-12 shadow-sm text-center space-y-6">
            <div className="w-16 h-16 rounded-3xl bg-amber-50 border border-amber-200 text-amber-600 flex items-center justify-center mx-auto">
              <Hourglass className="w-8 h-8 animate-spin" />
            </div>

            <div className="space-y-2 max-w-md mx-auto">
              <span className="text-xs font-bold uppercase tracking-wider text-amber-700">
                Working Memory Suppression Phase
              </span>
              <h2 className="text-2xl font-bold text-slate-900">
                Solve Arithmetic Problems
              </h2>
              <p className="text-xs text-slate-600 leading-relaxed">
                Solve each arithmetic problem before the 15-second timer ends. The study layout remains hidden during this task.
              </p>
            </div>

            {/* Distraction Timer Bar */}
            <div className="max-w-xs mx-auto space-y-1.5">
              <div className="flex justify-between text-xs font-bold text-slate-600">
                <span>Distraction Time Remaining</span>
                <span className="text-slate-900 tabular-nums">{distractionTime}s</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
                <div
                  className="bg-amber-500 h-2.5 rounded-full transition-all duration-1000"
                  style={{ width: `${(distractionTime / 15) * 100}%` }}
                />
              </div>
            </div>

            {/* Interactive Math Box */}
            <form onSubmit={handleMathSubmit} className="max-w-xs mx-auto p-6 rounded-2xl bg-slate-50 border border-slate-200 space-y-4">
              <div className="text-3xl font-extrabold text-slate-900 tracking-wide">
                {mathProblem.num1} {mathProblem.op} {mathProblem.num2} = ?
              </div>
              <div className="flex gap-2">
                <input
                  ref={mathInputRef}
                  type="number"
                  value={mathInput}
                  onChange={(e) => setMathInput(e.target.value)}
                  placeholder="Answer"
                  className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-center text-lg font-bold text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
                <button
                  type="submit"
                  className="px-5 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors"
                >
                  Submit
                </button>
              </div>
              <div className="text-xs font-semibold text-emerald-700">
                Problems solved: {mathSolvedCount}
              </div>
            </form>
          </div>
        )}

        {/* STEP 4: Recall & Reconstruction Phase */}
        {step === "recall" && (
          <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-100">
              <div className="space-y-1">
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-700">
                  Spatial Reconstruction Phase
                </span>
                <h2 className="text-2xl font-bold text-slate-900">
                  Place Each Object in Its Original Position
                </h2>
                  <p className="text-xs text-slate-600">
                    Choose an available object, then choose a cell. Use Tab and Enter or Space to place items. Select a placed cell to return its object to the bank.
                </p>
              </div>

              {/* Placed Counter */}
              <div className="flex items-center gap-2.5 bg-slate-50 border border-slate-200 px-4 py-2 rounded-2xl flex-shrink-0 self-start sm:self-auto">
                <CheckCircle2 className="w-4 h-4 text-indigo-600" />
                <span className="text-xs font-bold text-slate-800">
                  Placed {Object.keys(userGrid).length} of {SPATIAL_OBJECTS.length}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-start">
              {/* Interactive 4x4 Board */}
              <div className="md:col-span-7">
                <div className="aspect-square p-3 sm:p-4 rounded-3xl bg-slate-100/90 border border-slate-200 shadow-inner">
                  <div className="grid grid-cols-4 gap-2.5 sm:gap-3 h-full">
                    {Array.from({ length: 16 }, (_, idx) => {
                      const placedId = userGrid[idx];
                      const placedObj = placedId ? getSpatialObject(placedId) : undefined;
                      const row = Math.floor(idx / 4) + 1;
                      const col = (idx % 4) + 1;

                      return (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => handleCellClick(idx)}
                          aria-label={`Row ${row}, column ${col}${placedObj ? `, ${placedObj.name}` : ", empty"}${selectedTrayObject ? ", place selected object here" : ""}`}
                          className={`relative rounded-2xl flex flex-col items-center justify-center p-2 transition-all cursor-pointer ${
                            placedObj
                              ? "bg-white border-2 border-indigo-500 shadow-sm hover:border-rose-400"
                              : selectedTrayObject
                              ? "bg-indigo-50/70 border-2 border-dashed border-indigo-400 hover:bg-indigo-100/60"
                              : "bg-white/60 border border-slate-200 hover:bg-white"
                          }`}
                        >
                          <span className="absolute top-1 left-1.5 text-[9px] font-semibold text-slate-400">
                            {row},{col}
                          </span>

                          {placedObj ? (
                            <>
                              <div className="w-10 h-10 sm:w-12 sm:h-12 flex items-center justify-center">
                                <img
                                  src={placedObj.path}
                                  alt={placedObj.name}
                                  className="w-full h-full object-contain"
                                />
                              </div>
                              <span className="mt-1 text-[10px] sm:text-[11px] font-bold text-slate-800">
                                {placedObj.name}
                              </span>
                              <div
                                onClick={(e) => handleRemoveFromCell(idx, e)}
                                title="Remove from grid"
                                className="absolute -top-1.5 -right-1.5 w-5 h-5 rounded-full bg-slate-800 text-white flex items-center justify-center text-[10px] hover:bg-rose-600 transition-colors"
                              >
                                &times;
                              </div>
                            </>
                          ) : (
                            <span className="text-[10px] text-slate-300 font-medium">Empty</span>
                          )}
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>

              {/* Object Tray / Bank */}
              <div className="md:col-span-5 p-5 rounded-3xl bg-slate-50 border border-slate-200 space-y-4">
                <div className="space-y-1">
                  <h4 className="font-bold text-slate-900 text-sm">Object Bank</h4>
                  <p className="text-xs text-slate-500">
                    {selectedTrayObject
                      ? `Selected: "${getSpatialObject(selectedTrayObject)?.name}". Now click a grid cell.`
                      : "Click an available object to select it for placement."}
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-2.5">
                  {SPATIAL_OBJECTS.map((obj) => {
                    const isPlaced = Object.values(userGrid).includes(obj.id);
                    const isSelected = selectedTrayObject === obj.id;

                    return (
                      <button
                        key={obj.id}
                        type="button"
                        onClick={() => handleTrayObjectClick(obj.id)}
                        aria-pressed={isSelected}
                        aria-label={`${obj.name}${isPlaced ? ", already placed; select to move" : ", available"}`}
                        className={`flex items-center gap-2.5 p-2.5 rounded-2xl border text-left transition-all ${
                          isSelected
                            ? "bg-indigo-600 text-white border-indigo-600 shadow-md ring-2 ring-indigo-400"
                            : isPlaced
                            ? "bg-white/50 border-slate-200 text-slate-400 opacity-60 hover:opacity-100"
                            : "bg-white border-slate-200 text-slate-800 hover:border-slate-300 shadow-sm"
                        }`}
                      >
                        <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center flex-shrink-0">
                          <img src={obj.path} alt={obj.name} className="w-6 h-6 object-contain" />
                        </div>
                        <div className="min-w-0">
                          <span className="text-xs font-bold block truncate">{obj.name}</span>
                          <span className="text-[10px] block opacity-75">
                            {isPlaced ? "Placed on board" : "Available"}
                          </span>
                        </div>
                      </button>
                    );
                  })}
                </div>

                <div className="pt-2 border-t border-slate-200">
                  <button
                    type="button"
                    onClick={() => setUserGrid({})}
                    className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-slate-500 hover:text-slate-800"
                  >
                    <RefreshCw className="w-3 h-3" />
                    <span>Reset board placements</span>
                  </button>
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <span className="text-xs text-slate-500">
                You can submit even if some objects are left unplaced.
              </span>
              <button
                type="button"
                onClick={handleSubmit}
                disabled={submitting}
                className="inline-flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors shadow-sm disabled:opacity-50"
              >
                <span>{submitting ? "Evaluating Spatial Map..." : "Submit Spatial Reconstruction"}</span>
                <Send className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* STEP 5: Results View */}
        {step === "results" && (
          <div className="space-y-8">
            {/* Header Card */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div className="space-y-1">
                  <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-800 text-xs font-semibold">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Spatial Memory Results</span>
                  </div>
                  <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                    Reconstruction summary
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
                These counts compare your placements with the study layout. They describe this task only and are not a diagnosis or proof of a memory problem.
              </p>
            </div>

            {/* Metric Summary Cards */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                    Exact Location Matches
                  </span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                </div>
                <div className="text-3xl font-extrabold text-slate-900">
                  {scoredCorrect} <span className="text-sm font-normal text-slate-500">/ {scoredTargets}</span>
                </div>
                <div className="text-[11px] text-emerald-700 font-semibold">
                  {(scoredAccuracy * 100).toFixed(1)}% exact locations
                </div>
              </div>

              <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                    Misplaced objects
                  </span>
                  <Layers className="w-4 h-4 text-indigo-600" />
                </div>
                <div className="text-3xl font-extrabold text-slate-900">
                  {scoredMisplaced} <span className="text-sm font-normal text-slate-500">/ {scoredTargets}</span>
                </div>
                <div className="text-[11px] text-indigo-700 font-semibold">
                  Objects placed in a different cell
                </div>
              </div>

              <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                    Missing Objects
                  </span>
                  <Move className="w-4 h-4 text-amber-500" />
                </div>
                <div className="text-3xl font-extrabold text-slate-900">
                  {scoredMissing} <span className="text-sm font-normal text-slate-500">/ {scoredTargets}</span>
                </div>
                <div className="text-[11px] text-slate-500">
                  Missing objects left in the bank
                </div>
              </div>

              <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                    Mean displacement
                  </span>
                  <ShieldCheck className="w-4 h-4 text-teal-600" />
                </div>
                <div className="text-3xl font-extrabold text-slate-900">
                  {Number(scoredDistance).toFixed(2)} <span className="text-sm font-normal text-slate-500">cells</span>
                </div>
                <div className="text-[11px] text-teal-700 font-semibold">
                  Average straight-line distance for placed objects
                </div>
              </div>
            </div>

            {/* Side-by-Side Board Comparison */}
            <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-10 shadow-sm space-y-6">
              <div>
                <h3 className="text-xl font-bold text-slate-900">
                  Side-by-Side Spatial Reconstruction
                </h3>
                <p className="text-xs text-slate-600 mt-1">
                  Compare the original stimulus coordinates (left) with your post-distraction placement (right).
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* 1. Original Target Board */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-slate-600" />
                    <h4 className="font-bold text-slate-900 text-sm">Original Target Board</h4>
                  </div>
                  <div className="aspect-square p-3 rounded-2xl bg-slate-100 border border-slate-200">
                    <div className="grid grid-cols-4 gap-2 h-full">
                      {Array.from({ length: 16 }, (_, idx) => {
                        const target = targets.find((t) => t.cellIndex === idx);
                        const row = Math.floor(idx / 4) + 1;
                        const col = (idx % 4) + 1;
                        return (
                          <div
                            key={idx}
                            className={`relative rounded-xl flex flex-col items-center justify-center p-1.5 ${
                              target
                                ? "bg-white border border-slate-300 shadow-sm"
                                : "bg-white/40 border border-slate-200/50"
                            }`}
                          >
                            <span className="absolute top-1 left-1.5 text-[8px] font-semibold text-slate-400">
                              {row},{col}
                            </span>
                            {target && (
                              <>
                                <img
                                  src={target.object.path}
                                  alt={target.object.name}
                                  className="w-8 h-8 object-contain"
                                />
                                <span className="text-[9px] font-bold text-slate-800 truncate max-w-full">
                                  {target.object.name}
                                </span>
                              </>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* 2. Your Reconstruction Board */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-indigo-600" />
                    <h4 className="font-bold text-slate-900 text-sm">Your Reconstructed Board</h4>
                  </div>
                  <div className="aspect-square p-3 rounded-2xl bg-slate-100 border border-slate-200">
                    <div className="grid grid-cols-4 gap-2 h-full">
                      {Array.from({ length: 16 }, (_, idx) => {
                        const placedId = userGrid[idx];
                        const placedObj = placedId ? getSpatialObject(placedId) : undefined;
                        const targetAtCell = targets.find((t) => t.cellIndex === idx);
                        const isExact = placedObj && targetAtCell && placedObj.id === targetAtCell.object.id;
                        const isMisplaced = placedObj && (!targetAtCell || placedObj.id !== targetAtCell.object.id);
                        const row = Math.floor(idx / 4) + 1;
                        const col = (idx % 4) + 1;

                        return (
                          <div
                            key={idx}
                            className={`relative rounded-xl flex flex-col items-center justify-center p-1.5 ${
                              isExact
                                ? "bg-emerald-50 border-2 border-emerald-500 shadow-sm"
                                : isMisplaced
                                ? "bg-amber-50 border-2 border-amber-400 shadow-sm"
                                : "bg-white/40 border border-slate-200/50"
                            }`}
                          >
                            <span className="absolute top-1 left-1.5 text-[8px] font-semibold text-slate-400">
                              {row},{col}
                            </span>
                            {placedObj && (
                              <>
                                <img
                                  src={placedObj.path}
                                  alt={placedObj.name}
                                  className="w-8 h-8 object-contain"
                                />
                                <span className="text-[9px] font-bold text-slate-800 truncate max-w-full">
                                  {placedObj.name}
                                </span>
                                <div className="absolute top-1 right-1">
                                  {isExact ? (
                                    <Check className="w-3 h-3 text-emerald-600 stroke-[3]" />
                                  ) : (
                                    <AlertTriangle className="w-3 h-3 text-amber-500" />
                                  )}
                                </div>
                              </>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              </div>

              {/* Item-by-item distance table */}
              <div className="pt-4 border-t border-slate-100 space-y-3">
                <h4 className="font-bold text-slate-900 text-sm">Spatial Accuracy by Object</h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {placementEvaluations.map((ev) => {
                    const tr = Math.floor(ev.targetCell / 4) + 1;
                    const tc = (ev.targetCell % 4) + 1;
                    const pr = ev.placedCell !== undefined ? Math.floor(ev.placedCell / 4) + 1 : null;
                    const pc = ev.placedCell !== undefined ? (ev.placedCell % 4) + 1 : null;

                    return (
                      <div
                        key={ev.object.id}
                        className={`p-3 rounded-2xl border flex items-center justify-between ${
                          ev.isExact
                            ? "bg-emerald-50/50 border-emerald-200"
                            : ev.placedCell !== undefined
                            ? "bg-amber-50/50 border-amber-200"
                            : "bg-slate-50 border-slate-200"
                        }`}
                      >
                        <div className="flex items-center gap-3">
                          <img src={ev.object.path} alt={ev.object.name} className="w-8 h-8 object-contain" />
                          <div>
                            <span className="text-xs font-bold text-slate-900 block">{ev.object.name}</span>
                            <span className="text-[10px] text-slate-500">
                              Target: ({tr}, {tc}) &bull; Placed: {pr ? `(${pr}, ${pc})` : "Unplaced"}
                            </span>
                          </div>
                        </div>
                        <div className="text-right">
                          {ev.isExact ? (
                            <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-700 bg-emerald-100/60 px-2 py-0.5 rounded-full">
                              <Check className="w-3 h-3" /> Exact Match
                            </span>
                          ) : ev.placedCell !== undefined ? (
                            <span className="text-[11px] font-semibold text-amber-700">
                              &Delta; {ev.distance} grid units
                            </span>
                          ) : (
                            <span className="text-[11px] text-slate-400 font-medium">Omitted</span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Cognitive Psychology Explanations */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-sm space-y-3">
                <div className="w-9 h-9 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center justify-center">
                  <Brain className="w-5 h-5" />
                </div>
                  <h4 className="font-bold text-slate-900 text-base">
                  What the counts mean
                </h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  An exact match means the correct object is in its original cell. A misplaced object was placed in a
                  different cell. A missing object was left in the bank. Spatial accuracy is the number of exact matches
                  divided by the eight objects shown.
                </p>
              </div>

              <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-sm space-y-3">
                <div className="w-9 h-9 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center justify-center">
                  <Compass className="w-5 h-5" />
                </div>
                  <h4 className="font-bold text-slate-900 text-base">
                  Understanding displacement
                </h4>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Mean displacement is the average straight-line distance, in grid cells, for objects you placed. Missing
                  objects are not included in that distance. A score describes this one round and is not a diagnosis or
                  proof of a memory distortion.
                </p>
              </div>
            </div>

            {/* Study context */}
            <div className="p-6 rounded-3xl bg-slate-50 border border-slate-200 space-y-2">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-800">
                <ShieldCheck className="w-4 h-4 text-indigo-600" />
                <span>About this task</span>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                The results summarize your object and location placements in this round. They are for learning about
                task performance and should not be used as a psychological assessment.
              </p>
            </div>

            {/* Bottom Actions */}
            <div className="pt-4 flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-slate-200">
              <Link
                href="/experiments/word-association"
                className="inline-flex items-center gap-2 text-xs font-semibold text-indigo-700 hover:text-indigo-900 transition-colors"
              >
                <span>Explore Experiment 1: False Memory Test</span>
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
