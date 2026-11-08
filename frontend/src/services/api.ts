import axios from 'axios';
import type {
  User,
  AuthResponse,
  MessageResponse,
  Dataset,
  AnalysisRequest,
  AnalysisResponse,
  QualityReport,
  AnomalyResult,
  SQLResult,
  SQLGenerateResponse,
  SQLValidateResponse,
  ColumnGroups,
  HistoryItem,
} from '../types';

let inMemoryToken: string | null = null;

export const setAuthToken = (token: string | null) => {
  inMemoryToken = token;
  if (token) {
    sessionStorage.setItem('access_token', token);
  } else {
    sessionStorage.removeItem('access_token');
  }
};

export const getAuthToken = (): string | null => {
  if (!inMemoryToken) {
    inMemoryToken = sessionStorage.getItem('access_token');
  }
  return inMemoryToken;
};

export const getApiBaseUrl = (): string => {
  const envUrl = import.meta.env.VITE_API_URL;
  if (envUrl !== undefined && envUrl !== '') {
    return envUrl;
  }
  return import.meta.env.DEV ? 'http://localhost:8000' : '';
};

const API = axios.create({
  baseURL: getApiBaseUrl(),
  timeout: 120000,
  withCredentials: true, // Send HttpOnly cookies for refresh token & access token
});

// Request interceptor: attach bearer token
API.interceptors.request.use(
  (config) => {
    const token = getAuthToken();
    if (token && !config.headers.Authorization) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: handle 401 with silent refresh
API.interceptors.response.use(
  (res) => res,
  async (error) => {
    const originalRequest = error.config;
    if (
      error.response?.status === 401 &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('/auth/login') &&
      !originalRequest.url?.includes('/auth/signup') &&
      !originalRequest.url?.includes('/auth/refresh')
    ) {
      originalRequest._retry = true;
      try {
        const refreshRes = await axios.post<AuthResponse>(
          `${getApiBaseUrl()}/api/auth/refresh`,
          {},
          { withCredentials: true }
        );
        const newToken = refreshRes.data.access_token;
        setAuthToken(newToken);
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return API(originalRequest);
      } catch (refreshErr) {
        setAuthToken(null);
        return Promise.reject(refreshErr);
      }
    }
    const message = error.response?.data?.detail || error.message || 'An unexpected error occurred';
    return Promise.reject(new Error(message));
  }
);

// ── Auth API ─────────────────────────────────────────────────────────────────

export const authApi = {
  signup: (data: { full_name: string; email: string; password: string }) =>
    API.post<MessageResponse>('/api/auth/signup', data),

  login: (data: { email: string; password: string }) =>
    API.post<AuthResponse>('/api/auth/login', data),

  googleAuth: (idToken: string) =>
    API.post<AuthResponse>('/api/auth/google', { id_token: idToken }),

  sendOtp: (email: string, purpose: 'signup' | 'login' | 'password_reset' = 'login') =>
    API.post<MessageResponse>('/api/auth/send-otp', { email, purpose }),

  verifyOtp: (data: {
    email: string;
    otp: string;
    purpose: 'signup' | 'login' | 'password_reset';
    full_name?: string;
  }) => API.post<AuthResponse>('/api/auth/verify-otp', data),

  resendOtp: (email: string, purpose: 'signup' | 'login' | 'password_reset' = 'login') =>
    API.post<MessageResponse>('/api/auth/resend-otp', { email, purpose }),

  forgotPassword: (email: string) =>
    API.post<MessageResponse>('/api/auth/forgot-password', { email }),

  resetPassword: (data: { email: string; otp: string; new_password: string }) =>
    API.post<MessageResponse>('/api/auth/reset-password', data),

  refresh: () => API.post<AuthResponse>('/api/auth/refresh', {}),

  logout: () => API.post<MessageResponse>('/api/auth/logout', {}),

  me: () => API.get<User>('/api/auth/me'),
};

// ── Dataset API ──────────────────────────────────────────────────────────────

export const datasetApi = {
  upload: (file: File, sessionId: string = 'default') => {
    const form = new FormData();
    form.append('file', file);
    return API.post<Dataset>('/api/upload', form, {
      params: { session_id: sessionId },
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  list: (sessionId?: string) =>
    API.get<Dataset[]>('/api/datasets', { params: { session_id: sessionId } }),
  get: (id: string) => API.get<Dataset>(`/api/datasets/${id}`),
  preview: (id: string, limit = 20) =>
    API.get<{ dataset_id: string; columns: string[]; rows: Record<string, unknown>[]; total_rows: number }>(
      `/api/datasets/${id}/preview`,
      { params: { limit } }
    ),
  delete: (id: string) => API.delete<{ success: boolean; dataset_id: string }>(`/api/datasets/${id}`),
};

// ── Analysis API ─────────────────────────────────────────────────────────────

export const analysisApi = {
  ask: (req: AnalysisRequest) => API.post<AnalysisResponse>('/api/analyze', req),
  history: (sessionId?: string, datasetId?: string) =>
    API.get<HistoryItem[]>('/api/analysis/history', { params: { session_id: sessionId, dataset_id: datasetId } }),
};

export const qualityApi = {
  report: (datasetId: string) => API.get<QualityReport>(`/api/quality/${datasetId}`),
};

export const anomalyApi = {
  detect: (req: { dataset_id: string; column: string; method: string; threshold?: number }) =>
    API.post<AnomalyResult>('/api/anomaly/detect', req),
};

export const sqlApi = {
  generate: (req: { dataset_id: string; question: string; session_id?: string }) =>
    API.post<SQLGenerateResponse>('/api/sql/generate', req),
  execute: (req: { dataset_id: string; sql: string; session_id?: string }) =>
    API.post<SQLResult>('/api/sql/execute', req),
  validate: (sql: string) => API.post<SQLValidateResponse>('/api/sql/validate', { sql }),
};

export const visualizationApi = {
  create: (req: { dataset_id: string; chart_type: string; x_column: string; y_column: string; title?: string; color_column?: string }) =>
    API.post<{ chart_json: string; title: string }>('/api/visualize', req),
  columns: (datasetId: string) =>
    API.get<ColumnGroups>(`/api/visualize/columns/${datasetId}`),
};

export default API;
