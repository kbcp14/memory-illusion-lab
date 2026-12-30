/**
 * Memory Illusion Lab — TypeScript API Definitions
 * Mirrors FastAPI backend schemas in app/schemas/
 */

export interface DatasetSummary {
  n_participants: number;
  n_drm_lists: number;
  n_total_rows: number;
  false_recall_rate: number;
  false_recall_rate_immediate: number;
  false_recall_rate_delayed: number;
  class_imbalance_ratio: number;
  vocab_size: number;
  source: string;
  doi: string;
}

export interface ConditionStats {
  condition: string;
  false_recall_rate: number;
  n_observations: number;
}

export interface LureStats {
  lure_word: string;
  false_recall_rate: number;
}

export interface RetentionComparison {
  immediate_rate: number;
  delayed_12h_rate: number;
  conditions: Record<string, number>;
  note: string;
}

export interface MemoryDistortionSummary {
  overall_false_recall_rate: number;
  serial_position_correlation: number;
  class_balance: Record<string, number>;
  studied_recall_distribution: Record<string, number>;
  top_lures: string[];
  research_note: string;
}

export interface ModelMetric {
  model_name: string;
  setting: "pre_recall" | "post_recall";
  roc_auc: number;
  pr_auc: number;
  f1: number;
  accuracy: number;
  precision: number;
  recall: number;
  threshold: number;
  parameters?: number;
}

export interface ModelComparison {
  models: ModelMetric[];
  best_pre_recall_model: string;
  best_pre_recall_roc_auc: number;
  note: string;
}

export interface FeatureImportance {
  pre_recall_features: { feature: string; importance: number }[];
  post_recall_features: { feature: string; importance: number }[];
  note: string;
  chart_path: string;
}

export type ExperimentType = "word_association" | "visual_memory" | "memory_delay";
export type StudyCondition = "immediate" | "wake" | "sleep";
export type RetentionInterval = "immediate" | "12h";

export interface StartSessionRequest {
  experiment_type: ExperimentType;
  study_condition?: StudyCondition;
  retention_interval?: RetentionInterval;
}

export interface SessionResponse {
  session_id: string;
  experiment_type: ExperimentType;
  study_condition: StudyCondition | null;
  retention_interval: RetentionInterval | null;
  status: "started" | "completed" | "abandoned";
  started_at: string;
}

export interface Stimulus {
  id: number;
  stimulus_text: string;
  stimulus_type: "studied_word" | "critical_lure" | "distractor" | "image" | "spatial_object";
  presentation_order: number;
  is_critical_lure: boolean;
  was_presented: boolean;
}

export interface ResponseItem {
  participant_response: string;
  response_time_ms?: number;
}

export interface SubmitResponsesRequest {
  responses: ResponseItem[];
}

export interface ScoringResult {
  correct_recall_count: number;
  false_recall_count: number;
  intrusion_count: number;
  omission_count: number;
  studied_recall_rate: number;
  false_recall_rate: number;
  correct_recognition_count?: number;
  false_recognition_count?: number;
  correct_recognition_rate: number;
  false_recognition_rate: number;
  critical_lure_word?: string;
  spatial_total_targets?: number;
  spatial_correct_location_count?: number;
  spatial_misplaced_count?: number;
  spatial_missing_count?: number;
  spatial_accuracy_rate?: number;
  average_displacement_distance?: number;
}

export interface ModelPrediction {
  model_name: string;
  prediction_type: string;
  lure_word: string;
  predicted_probability: number;
  classification: number;
  threshold_used: number;
  model_version: string;
  disclaimer: string;
}

export interface SessionResultsResponse {
  session_id: string;
  experiment_type: ExperimentType;
  status: string;
  scoring: ScoringResult | null;
  ml_predictions: ModelPrediction[];
}

export interface PreRecallPredictionRequest {
  lure_word: string;
  studied_words: string;
  sleep_condition: StudyCondition;
  is_delayed: number;
}

export interface PreRecallPredictionResponse {
  model_name: string;
  prediction_type: string;
  lure_word: string;
  studied_words: string;
  sleep_condition: string;
  predicted_probability: number;
  classification: number;
  threshold_used: number;
  model_version: string;
  disclaimer: string;
}

export interface PostRecallAnalysisRequest {
  lure_word: string;
  sleep_condition: StudyCondition;
  is_delayed: number;
  studied_recall_rate: number;
  n_studied_recalled: number;
  mean_serial_position: number;
}

export interface PostRecallAnalysisResponse {
  model_name: string;
  prediction_type: string;
  lure_word: string;
  sleep_condition: string;
  studied_recall_rate: number;
  predicted_probability: number;
  classification: number;
  threshold_used: number;
  model_version: string;
  disclaimer: string;
}

export interface DRMListInfo {
  lure_word: string;
  studied_words: string[];
  list_length: number;
}

export interface DRMListsResponse {
  total_lists: number;
  lists: DRMListInfo[];
}
