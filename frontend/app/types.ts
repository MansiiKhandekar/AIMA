export interface WatchlistItem {
  id: string;
  ticker: string;
  sector: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface SentimentResult {
  bullish_pct: number;
  bearish_pct: number;
  neutral_pct: number;
  article_count: number;
  reddit_mention_count: number;
  sentiment_label: string;
  top_catalysts: string[] | null;
}

export interface FalseBreakoutAnalysis {
  false_breakout_probability: number;
  risk_label: string;
  volume_weakness_score: number;
  volatility_instability_score: number;
  sentiment_contradiction_score: number;
  risk_flags: string[] | null;
}

export interface ReasoningReport {
  headline: string;
  trust_reasons: string[] | null;
  caution_reasons: string[] | null;
  key_catalysts: string[] | null;
  risk_summary: string | null;
  confidence_narrative: string | null;
  uncertainty_statement: string | null;
  model_used: string;
}

export interface SignalOutcome {
  id: string;
  price_at_signal: number;
  price_24h: number | null;
  price_72h: number | null;
  price_7d: number | null;
  was_correct: boolean | null;
  actual_move_pct: number | null;
}

export interface BreakoutSignal {
  id: string;
  run_id: string;
  ticker: string;
  current_price: number;
  resistance_level: number;
  breakout_pct: number;
  volume_ratio: number;
  momentum_score: number;
  rsi: number | null;
  raw_confidence: number;
  final_confidence: number;
  signal_rank: number | null;
  false_breakout_probability: number;
  risk_label: string;
  sentiment_label: string;
  status: 'active' | 'expired' | 'invalidated';
  detected_at: string;
  
  // Nested relations in Detail endpoint
  sentiment?: SentimentResult | null;
  false_breakout?: FalseBreakoutAnalysis | null;
  reasoning?: ReasoningReport | null;
  outcome?: SignalOutcome | null;
}

export interface PipelineRun {
  id: string;
  status: 'running' | 'completed' | 'failed';
  tickers_scanned: number;
  signals_found: number;
  duration_ms: number | null;
  error_message: string | null;
  triggered_at: string;
}

export interface PipelineStatus {
  is_running: boolean;
  last_run_at: string | null;
  last_run_id: string | null;
}

export interface ConfidenceWeight {
  id: string;
  version: string;
  volume_weight: number;
  momentum_weight: number;
  sentiment_weight: number;
  false_breakout_weight: number;
  accuracy_on_fit: number;
  signals_used_for_fit: number;
  is_active: boolean;
  created_at: string;
}

export interface AgentStatus {
  name: string;
  status: 'idle' | 'running' | 'completed' | 'failed';
  last_duration_ms: number | null;
  error: string | null;
}

export interface AgentStatusResponse {
  agents: AgentStatus[];
  pipeline_status: PipelineStatus;
}
