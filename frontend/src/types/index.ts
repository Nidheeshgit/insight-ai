// INSIGHT AI — TypeScript Types

export interface User {
  id: string;
  full_name: string;
  email: string;
  email_verified: boolean;
  profile_picture?: string | null;
  created_at: string;
}

export interface AuthResponse {
  user: User;
  access_token: string;
  token_type: string;
  message?: string;
}

export interface MessageResponse {
  message: string;
  success: boolean;
  cooldown_seconds?: number;
}

export interface Dataset {
  dataset_id: string;
  user_id?: string;
  filename: string;
  rows: number;
  columns: number;
  column_names: string[];
  column_types: Record<string, string>;
  missing_values: number;
  duplicate_rows: number;
  file_size: number;
  upload_time: string;
  quality_score: number;
  session_id?: string;
  preview?: Record<string, unknown>[];
}

export interface AnalysisRequest {
  dataset_id: string;
  question: string;
  session_id: string;
}

export interface AnalysisResponse {
  success: boolean;
  question: string;
  answer: string;
  chart?: string;
  analysis_type: string;
  key_findings: string[];
  session_id: string;
  analysis_id: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  chart?: string;
  key_findings?: string[];
  timestamp: Date;
  isStreaming?: boolean;
}

export interface ColumnQuality {
  column: string;
  dtype: string;
  missing_count: number;
  missing_pct: number;
  unique_count: number;
  is_constant: boolean;
  quality_score: number;
}

export interface QualityReport {
  dataset_id: string;
  quality_score: number;
  total_rows: number;
  total_columns: number;
  missing_values: Record<string, number>;
  missing_percentage: Record<string, number>;
  duplicate_rows: number;
  empty_columns: string[];
  constant_columns: string[];
  data_types: Record<string, string>;
  recommendations: string[];
  column_quality: ColumnQuality[];
}

export interface NormalRange {
  lower: number;
  upper: number;
}

export interface AnomalyRecord {
  index: number;
  value: number;
  reason: string;
  score: number;
}

export interface AnomalyResult {
  method: string;
  column: string;
  normal_range: NormalRange;
  anomaly_count: number;
  total_count: number;
  anomaly_percentage: number;
  anomalies: AnomalyRecord[];
  chart_data?: string;
}

export interface SQLResult {
  columns: string[];
  rows: unknown[][];
  row_count: number;
  execution_time_ms: number;
}

export interface SQLGenerateResponse {
  sql: string;
  explanation: string;
}

export interface SQLValidateResponse {
  valid: boolean;
  safe: boolean;
  error?: string;
}

export interface ColumnGroups {
  numeric: string[];
  categorical: string[];
  datetime: string[];
}

export interface HistoryItem {
  analysis_id: string;
  user_id?: string;
  dataset_id: string;
  question: string;
  answer: string;
  chart?: string;
  key_findings: string[];
  analysis_type: string;
  timestamp: string;
  session_id: string;
}

export type ChartType = 'bar' | 'hbar' | 'line' | 'pie' | 'scatter' | 'histogram' | 'box';
