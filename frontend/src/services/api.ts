// API Service client for ResearchLens AI FastAPI Backend

const API_BASE_URL = 'http://localhost:8000/api';

export interface ConfigDetails {
  use_mock_ai: boolean;
  ai_model: string;
  api_key_configured: boolean;
  masked_api_key: string;
}

export interface ConfigUpdate {
  api_key: string;
  ai_model: string;
  use_mock_ai: boolean;
}

export interface FileDetail {
  filename: string;
  pages: number;
}

export interface LibraryStats {
  total_chunks: number;
  total_files: number;
  files_list: string[];
  file_details: FileDetail[];
}

export interface UploadResponse {
  status: string;
  filename: string;
  page_count: number;
  chunk_count: number;
  duration_seconds: number;
}

export interface Citation {
  source: string;
  page: number;
  excerpt: string;
}

export interface ChatResponse {
  answer: string;
  citations: Citation[];
  duration_seconds: number;
}

export interface SummaryResponse {
  summary: string;
}

export interface ComparisonResponse {
  comparison: string;
}

export interface GapsResponse {
  report: string;
}

export interface UploadLog {
  filename: string;
  page_count: number;
  chunk_count: number;
  ingest_time_seconds: number;
  timestamp: number;
}

export interface QueryLog {
  query: string;
  citation_count: number;
  latency_seconds: number;
  timestamp: number;
}

export interface SystemMetrics {
  total_papers_indexed: number;
  total_chunks_indexed: number;
  total_queries_served: number;
  average_query_latency: number;
  average_ingest_latency: number;
}

export interface AnalyticsData {
  uploads: UploadLog[];
  queries: QueryLog[];
  system_metrics: SystemMetrics;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export const api = {
  // Config
  getConfig: () => request<ConfigDetails>('/config'),
  updateConfig: (config: ConfigUpdate) => request<{ status: string; message: string }>('/config', {
    method: 'POST',
    body: JSON.stringify(config),
  }),
  testConfig: (api_key: string, ai_model: string) => request<{ status: string; message: string }>('/config/test', {
    method: 'POST',
    body: JSON.stringify({ api_key, ai_model }),
  }),

  // Library
  getLibrary: () => request<LibraryStats>('/files'),
  uploadFile: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE_URL}/files/upload`, {
      method: 'POST',
      body: formData,
      // Note: Let fetch set Content-Type header with the boundary
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || 'Upload failed');
    }
    
    return response.json() as Promise<UploadResponse>;
  },
  deleteFile: (filename: string) => request<{ status: string; message: string }>(`/files/${encodeURIComponent(filename)}`, {
    method: 'DELETE',
  }),

  // RAG Operations
  chat: (query: string, filterFile?: string) => request<ChatResponse>('/chat', {
    method: 'POST',
    body: JSON.stringify({ query, filter_file: filterFile || null }),
  }),
  summarize: (filename: string) => request<SummaryResponse>('/summarize', {
    method: 'POST',
    body: JSON.stringify({ filename }),
  }),
  compare: (filenames: string[], focusQuery?: string) => request<ComparisonResponse>('/compare', {
    method: 'POST',
    body: JSON.stringify({ filenames, focus_query: focusQuery || '' }),
  }),
  getGaps: (filenames: string[]) => request<GapsResponse>('/gaps', {
    method: 'POST',
    body: JSON.stringify({ filenames }),
  }),

  // Analytics
  getAnalytics: () => request<AnalyticsData>('/analytics'),
  resetAnalytics: () => request<{ status: string; message: string }>('/analytics', {
    method: 'DELETE',
  }),
};
