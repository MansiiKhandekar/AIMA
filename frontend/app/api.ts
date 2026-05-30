import {
  BreakoutSignal,
  PipelineStatus,
  PipelineRun,
  ConfidenceWeight,
  AgentStatusResponse,
  WatchlistItem,
} from './types';

const API_BASE = 'http://localhost:8000/api/v1';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers || {}),
    },
  });

  if (!response.ok) {
    let errorDetail = '';
    try {
      const errBody = await response.json();
      errorDetail = errBody?.detail || response.statusText;
    } catch {
      errorDetail = response.statusText;
    }
    throw new Error(errorDetail || `API request failed with status ${response.status}`);
  }

  return response.json();
}

export const api = {
  // ─── Signals ───────────────────────────────────────────────────────────────
  async getLiveSignals(limit = 20): Promise<BreakoutSignal[]> {
    return request<BreakoutSignal[]>(`/signals/live?limit=${limit}`);
  },

  async getSignals(params: {
    status?: string;
    sentiment?: string;
    risk?: string;
    min_confidence?: number;
    max_false_breakout?: number;
    limit?: number;
    offset?: number;
    sort_by?: string;
  }): Promise<{ items: BreakoutSignal[]; total: number; limit: number; offset: number }> {
    const query = new URLSearchParams();
    if (params.status) query.append('status', params.status);
    if (params.sentiment) query.append('sentiment', params.sentiment);
    if (params.risk) query.append('risk', params.risk);
    if (params.min_confidence !== undefined) query.append('min_confidence', String(params.min_confidence));
    if (params.max_false_breakout !== undefined) query.append('max_false_breakout', String(params.max_false_breakout));
    if (params.limit !== undefined) query.append('limit', String(params.limit));
    if (params.offset !== undefined) query.append('offset', String(params.offset));
    if (params.sort_by) query.append('sort_by', params.sort_by);

    return request<{ items: BreakoutSignal[]; total: number; limit: number; offset: number }>(
      `/signals?${query.toString()}`
    );
  },

  async getSignalDetail(signalId: string): Promise<BreakoutSignal> {
    return request<BreakoutSignal>(`/signals/${signalId}`);
  },

  async recordOutcome(signalId: string, payload: {
    was_correct: boolean;
    actual_move_pct?: number;
    price_24h?: number;
    price_72h?: number;
    price_7d?: number;
  }): Promise<{ success: boolean; message: string }> {
    return request<{ success: boolean; message: string }>(`/signals/${signalId}/outcome`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  // ─── Pipeline ──────────────────────────────────────────────────────────────
  async getPipelineStatus(): Promise<PipelineStatus> {
    return request<PipelineStatus>('/pipeline/status');
  },

  async triggerPipelineRun(): Promise<{ run_id: string; message: string; status: string }> {
    return request<{ run_id: string; message: string; status: string }>('/pipeline/run', {
      method: 'POST',
    });
  },

  async getPipelineRuns(limit = 20): Promise<PipelineRun[]> {
    return request<PipelineRun[]>(`/pipeline/runs?limit=${limit}`);
  },

  // ─── Agents & Weights ──────────────────────────────────────────────────────
  async getAgentStatus(): Promise<AgentStatusResponse> {
    return request<AgentStatusResponse>('/agents/status');
  },

  async getActiveWeights(): Promise<ConfidenceWeight | null> {
    return request<ConfidenceWeight | null>('/agents/weights');
  },

  async getWeightsHistory(limit = 10): Promise<ConfidenceWeight[]> {
    return request<ConfidenceWeight[]>(`/agents/weights/history?limit=${limit}`);
  },

  // ─── Watchlist ─────────────────────────────────────────────────────────────
  async getWatchlist(): Promise<WatchlistItem[]> {
    return request<WatchlistItem[]>('/watchlist');
  },

  async addToWatchlist(ticker: string, sector = 'Technology'): Promise<WatchlistItem> {
    return request<WatchlistItem>('/watchlist', {
      method: 'POST',
      body: JSON.stringify({ ticker, sector }),
    });
  },

  async removeFromWatchlist(ticker: string): Promise<{ success: boolean; message: string }> {
    return request<{ success: boolean; message: string }>(`/watchlist/${ticker}`, {
      method: 'DELETE',
    });
  },

  // ─── On-Demand Scanner ─────────────────────────────────────────────────────
  async analyzeStock(ticker: string): Promise<{
    ticker: string;
    breakout_detected: boolean;
    confidence_score: number;
    volume_spike: boolean;
    momentum_strength: 'strong' | 'medium' | 'weak';
    summary: string;
  }> {
    return request<{
      ticker: string;
      breakout_detected: boolean;
      confidence_score: number;
      volume_spike: boolean;
      momentum_strength: 'strong' | 'medium' | 'weak';
      summary: string;
    }>('/market-scanner/analyze-stock', {
      method: 'POST',
      body: JSON.stringify({ ticker }),
    });
  },

  // ─── Analytics Summary ─────────────────────────────────────────────────────
  async getAnalyticsSummary(): Promise<{
    total_signals_all_time: number;
    signals_with_outcome: number;
    overall_accuracy: number;
    message: string;
  }> {
    return request<{
      total_signals_all_time: number;
      signals_with_outcome: number;
      overall_accuracy: number;
      message: string;
    }>('/analytics/summary');
  },
};
