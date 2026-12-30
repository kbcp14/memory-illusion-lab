/**
 * Memory Illusion Lab — API Client Service
 * Connects to FastAPI backend using NEXT_PUBLIC_API_URL
 */
import {
  DatasetSummary,
  ConditionStats,
  LureStats,
  RetentionComparison,
  MemoryDistortionSummary,
  ModelMetric,
  ModelComparison,
  FeatureImportance,
  StartSessionRequest,
  SessionResponse,
  Stimulus,
  SubmitResponsesRequest,
  SessionResultsResponse,
  PreRecallPredictionRequest,
  PreRecallPredictionResponse,
  PostRecallAnalysisRequest,
  PostRecallAnalysisResponse,
  DRMListsResponse,
} from "../types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  try {
    const res = await fetch(url, { ...options, headers });
    if (!res.ok) {
      let errorMsg = `HTTP Error ${res.status}: ${res.statusText}`;
      try {
        const errJson = await res.json();
        if (errJson.detail) {
          errorMsg = typeof errJson.detail === "string" ? errJson.detail : JSON.stringify(errJson.detail);
        }
      } catch {
        // use fallback errorMsg
      }
      throw new Error(errorMsg);
    }
    return (await res.json()) as T;
  } catch (error: any) {
    console.error(`API Error on ${endpoint}:`, error);
    throw error;
  }
}

export const api = {
  // System Health
  getHealth: () => request<{ status: string; app: string; version: string; database: string }>("/api/health"),
  getModelHealth: () => request<Record<string, boolean>>("/api/health/models"),

  // Analytics & Research
  getDatasetSummary: () => request<DatasetSummary>("/api/dataset/summary"),
  getFalseRecallByCondition: () => request<ConditionStats[]>("/api/analytics/false-recall-by-condition"),
  getTopCriticalLures: (topN: number = 15) => request<LureStats[]>(`/api/analytics/top-critical-lures?top_n=${topN}`),
  getRetentionComparison: () => request<RetentionComparison>("/api/analytics/retention-comparison"),
  getMemoryDistortionSummary: () => request<MemoryDistortionSummary>("/api/analytics/memory-distortion"),

  // Models
  getModelMetrics: () => request<ModelMetric[]>("/api/model/metrics"),
  getModelComparison: () => request<ModelComparison>("/api/model/comparison"),
  getFeatureImportance: () => request<FeatureImportance>("/api/model/feature-importance"),

  // Experiments
  startExperiment: (data: StartSessionRequest) =>
    request<SessionResponse>("/api/experiments/start", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getSession: (sessionId: string) => request<SessionResponse>(`/api/experiments/${sessionId}`),
  getStimuli: (sessionId: string) => request<Stimulus[]>(`/api/experiments/${sessionId}/stimuli`),
  getVisualMemoryDistractors: (sessionId: string) =>
    request<Stimulus[]>(`/api/experiments/${sessionId}/recognition-distractors`),
  submitResponses: (sessionId: string, data: SubmitResponsesRequest) =>
    request<SessionResponse>(`/api/experiments/${sessionId}/submit`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  submitVisualRecognitionResponses: (sessionId: string, data: SubmitResponsesRequest) =>
    request<SessionResponse>(`/api/experiments/${sessionId}/submit-visual-recognition`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getResults: (sessionId: string) => request<SessionResultsResponse>(`/api/experiments/${sessionId}/results`),

  // Direct Predictions
  getDRMLists: () => request<DRMListsResponse>("/api/predict/drm-lists"),
  predictFalseRecall: (data: PreRecallPredictionRequest) =>
    request<PreRecallPredictionResponse>("/api/predict/false-recall", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  postRecallAnalysis: (data: PostRecallAnalysisRequest) =>
    request<PostRecallAnalysisResponse>("/api/predict/post-recall-analysis", {
      method: "POST",
      body: JSON.stringify(data),
    }),
};
