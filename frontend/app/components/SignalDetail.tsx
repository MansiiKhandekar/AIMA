'use client';

import React, { useState, useEffect } from 'react';
import {
  FileText,
  ThumbsUp,
  AlertOctagon,
  Award,
  Globe,
  TrendingUp,
  CheckCircle,
  XCircle,
  HelpCircle,
  Calendar,
  DollarSign,
  TrendingDown,
  Cpu,
} from 'lucide-react';
import { api } from '../api';
import { BreakoutSignal } from '../types';

interface SignalDetailProps {
  signalId: string;
  onRefreshList: () => void;
}

type TabType = 'reasoning' | 'sentiment' | 'false_breakout' | 'tech' | 'outcome';

export default function SignalDetail({ signalId, onRefreshList }: SignalDetailProps) {
  const [signal, setSignal] = useState<BreakoutSignal | null>(null);
  const [activeTab, setActiveTab] = useState<TabType>('reasoning');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Outcome Form State
  const [wasCorrect, setWasCorrect] = useState<boolean | null>(null);
  const [actualMovePct, setActualMovePct] = useState('');
  const [isSubmittingOutcome, setIsSubmittingOutcome] = useState(false);

  const loadSignal = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.getSignalDetail(signalId);
      setSignal(data);
      setWasCorrect(null);
      setActualMovePct('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load signal details');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadSignal();
  }, [signalId]);

  if (isLoading) {
    return (
      <div className="glass-panel p-8 rounded-xl border border-white/5 bg-slate-900/40 h-full flex flex-col items-center justify-center gap-3">
        <div className="h-8 w-8 rounded-full border-2 border-blue-500 border-t-transparent animate-spin"></div>
        <p className="text-xs text-slate-400 font-medium">Assembling multi-agent intelligence reports...</p>
      </div>
    );
  }

  if (error || !signal) {
    return (
      <div className="glass-panel p-8 rounded-xl border border-white/5 bg-slate-900/40 h-full flex flex-col items-center justify-center gap-2">
        <AlertOctagon className="h-8 w-8 text-red-400" />
        <p className="text-sm font-bold text-slate-300">Analysis Unretrievable</p>
        <p className="text-xs text-slate-500">{error || 'Please select a signal to view detail.'}</p>
      </div>
    );
  }

  const handleOutcomeSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (wasCorrect === null) return;
    setIsSubmittingOutcome(true);
    try {
      const payload: any = {
        was_correct: wasCorrect,
        price_24h: signal.current_price * (1 + (wasCorrect ? 0.02 : -0.02)), // realistic mocks
      };
      if (actualMovePct) {
        payload.actual_move_pct = parseFloat(actualMovePct);
      }
      await api.recordOutcome(signal.id, payload);
      await loadSignal();
      onRefreshList();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to record outcome');
    } finally {
      setIsSubmittingOutcome(false);
    }
  };

  return (
    <div className="glass-panel p-5 rounded-xl border border-white/5 bg-slate-900/40 h-full flex flex-col justify-between overflow-hidden">
      {/* ─── Detail Header ─── */}
      <div className="border-b border-white/5 pb-4 mb-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-3">
          <div>
            <div className="flex items-center gap-2.5">
              <span className="text-2xl font-extrabold tracking-tight text-white">{signal.ticker}</span>
              <span className="text-xs px-2.5 py-0.5 rounded bg-slate-800 border border-white/5 text-slate-400">
                {signal.sentiment_label} Trend
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Breakout detected at **${signal.current_price.toFixed(2)}** (Above **${signal.resistance_level.toFixed(2)}**)
            </p>
          </div>

          {/* Confidence Comparison Widget */}
          <div className="flex items-center gap-3 bg-slate-950/60 px-4 py-2 rounded-lg border border-white/5">
            <div>
              <span className="text-[9px] text-slate-500 uppercase tracking-wider block font-semibold">Raw Scanner</span>
              <span className="text-sm font-extrabold text-slate-400">{Math.round(signal.raw_confidence * 100)}%</span>
            </div>
            <div className="h-6 w-px bg-white/10"></div>
            <div>
              <span className="text-[9px] text-blue-400 uppercase tracking-wider block font-extrabold flex items-center gap-0.5">
                <Award className="h-3 w-3" /> Optimized
              </span>
              <span className="text-sm font-extrabold text-blue-400 text-glow-blue">
                {Math.round(signal.final_confidence * 100)}%
              </span>
            </div>
          </div>
        </div>

        {/* Tab Selection */}
        <div className="flex flex-wrap gap-1.5 border-b border-white/5 pb-1">
          {(
            [
              { id: 'reasoning', label: 'Explainable Reasoning', icon: FileText },
              { id: 'sentiment', label: 'Sentiment Intelligence', icon: Globe },
              { id: 'false_breakout', label: 'False Breakout Risk', icon: AlertOctagon },
              { id: 'tech', label: 'Technical Profile', icon: TrendingUp },
              { id: 'outcome', label: 'Outcome Review', icon: CheckCircle },
            ] as const
          ).map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as TabType)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-t text-xs font-bold transition-all cursor-pointer border-b-2 -mb-[1px] ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-400 bg-blue-500/5'
                  : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-white/[0.02]'
              }`}
            >
              <tab.icon className="h-3.5 w-3.5" />
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* ─── Detail Body Content ─── */}
      <div className="flex-1 overflow-y-auto pr-1 mb-4 min-h-[300px]">
        {/* Tab 1: Reasoning */}
        {activeTab === 'reasoning' && signal.reasoning && (
          <div className="space-y-4">
            {/* Headline */}
            <div className="p-3 bg-blue-950/20 border border-blue-500/20 rounded-lg">
              <span className="text-[9px] text-blue-400 uppercase tracking-wider font-extrabold block mb-1">
                LLM Executive Briefing ({signal.reasoning.model_used})
              </span>
              <h3 className="text-sm font-bold text-slate-100 leading-snug">{signal.reasoning.headline}</h3>
            </div>

            {/* Trust vs Caution Lists */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-3.5 rounded-lg bg-emerald-950/10 border border-emerald-500/10">
                <span className="text-xs font-extrabold text-emerald-400 flex items-center gap-1.5 mb-2.5">
                  <CheckCircle className="h-3.5 w-3.5" />
                  Technical Trust Factors
                </span>
                <ul className="space-y-2">
                  {signal.reasoning.trust_reasons ? (
                    signal.reasoning.trust_reasons.map((r, idx) => (
                      <li key={idx} className="text-[11px] text-slate-300 leading-normal flex items-start gap-1.5">
                        <span className="text-emerald-500 mt-0.5">•</span>
                        {r}
                      </li>
                    ))
                  ) : (
                    <li className="text-[11px] text-slate-500 italic">No trust factors parsed.</li>
                  )}
                </ul>
              </div>

              <div className="p-3.5 rounded-lg bg-red-950/10 border border-red-500/10">
                <span className="text-xs font-extrabold text-red-400 flex items-center gap-1.5 mb-2.5">
                  <XCircle className="h-3.5 w-3.5" />
                  Caution & Risk Warnings
                </span>
                <ul className="space-y-2">
                  {signal.reasoning.caution_reasons ? (
                    signal.reasoning.caution_reasons.map((r, idx) => (
                      <li key={idx} className="text-[11px] text-slate-300 leading-normal flex items-start gap-1.5">
                        <span className="text-red-500 mt-0.5">•</span>
                        {r}
                      </li>
                    ))
                  ) : (
                    <li className="text-[11px] text-slate-500 italic">No warnings parsed.</li>
                  )}
                </ul>
              </div>
            </div>

            {/* Narratives */}
            <div className="space-y-3.5 bg-slate-950/30 p-4 rounded-lg border border-white/5">
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Confidence Narrative
                </span>
                <p className="text-xs text-slate-300 leading-relaxed">{signal.reasoning.confidence_narrative}</p>
              </div>
              <div className="h-px bg-white/5"></div>
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Risk & Uncertainty Statement
                </span>
                <p className="text-xs text-slate-300 leading-relaxed">{signal.reasoning.uncertainty_statement}</p>
              </div>
            </div>
          </div>
        )}

        {/* Tab 2: Sentiment */}
        {activeTab === 'sentiment' && signal.sentiment && (
          <div className="space-y-5">
            {/* Ratios & Volume Stats */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="bg-slate-950/40 p-3 rounded-lg border border-white/5 text-center">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  News Articles
                </span>
                <span className="text-lg font-extrabold text-slate-100">{signal.sentiment.article_count}</span>
              </div>
              <div className="bg-slate-950/40 p-3 rounded-lg border border-white/5 text-center">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Reddit Mentions
                </span>
                <span className="text-lg font-extrabold text-slate-100">{signal.sentiment.reddit_mention_count}</span>
              </div>
              <div className="bg-slate-950/40 p-3 rounded-lg border border-white/5 text-center">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Overall Label
                </span>
                <span className={`text-lg font-extrabold block uppercase ${
                  signal.sentiment.sentiment_label === 'BULLISH'
                    ? 'text-emerald-400 text-glow-green'
                    : signal.sentiment.sentiment_label === 'BEARISH'
                    ? 'text-red-400 text-glow-red'
                    : 'text-slate-400'
                }`}>
                  {signal.sentiment.sentiment_label}
                </span>
              </div>
            </div>

            {/* Sentiment Meter */}
            <div className="bg-slate-950/40 p-4 rounded-lg border border-white/5">
              <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-3">
                Sentiment Multi-Factor Distribution
              </span>
              
              <div className="h-6 w-full rounded overflow-hidden flex mb-2">
                <div
                  style={{ width: `${signal.sentiment.bullish_pct * 100}%` }}
                  className="bg-emerald-500 h-full flex items-center justify-center text-[9px] font-extrabold text-white"
                  title="Bullish Sentiment"
                >
                  {Math.round(signal.sentiment.bullish_pct * 100)}%
                </div>
                <div
                  style={{ width: `${signal.sentiment.neutral_pct * 100}%` }}
                  className="bg-slate-600 h-full flex items-center justify-center text-[9px] font-extrabold text-white"
                  title="Neutral Sentiment"
                >
                  {Math.round(signal.sentiment.neutral_pct * 100)}%
                </div>
                <div
                  style={{ width: `${signal.sentiment.bearish_pct * 100}%` }}
                  className="bg-red-500 h-full flex items-center justify-center text-[9px] font-extrabold text-white"
                  title="Bearish Sentiment"
                >
                  {Math.round(signal.sentiment.bearish_pct * 100)}%
                </div>
              </div>

              <div className="flex justify-between text-[9px] text-slate-500 font-bold uppercase mt-1">
                <span className="text-emerald-400">Bullish</span>
                <span>Neutral</span>
                <span className="text-red-400">Bearish</span>
              </div>
            </div>

            {/* News Catalysts */}
            <div>
              <span className="text-xs font-bold text-slate-200 uppercase tracking-wider block mb-2">
                Identified News & Social Catalysts
              </span>
              <div className="flex flex-col gap-2">
                {signal.sentiment.top_catalysts ? (
                  signal.sentiment.top_catalysts.map((cat, idx) => (
                    <div key={idx} className="p-2.5 rounded bg-slate-950/30 border border-white/5 text-[11px] text-slate-300 leading-normal">
                      {cat}
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-500 italic">No sentiment catalysts extracted.</p>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Tab 3: False Breakout */}
        {activeTab === 'false_breakout' && signal.false_breakout && (
          <div className="space-y-4">
            {/* Probability Block */}
            <div className="bg-slate-950/40 p-4 rounded-lg border border-white/5 flex items-center justify-between">
              <div>
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  False Breakout Risk Probability
                </span>
                <span className={`text-2xl font-black ${
                  signal.false_breakout.false_breakout_probability >= 0.6
                    ? 'text-red-400 text-glow-red'
                    : signal.false_breakout.false_breakout_probability >= 0.3
                    ? 'text-amber-400'
                    : 'text-emerald-400 text-glow-green'
                }`}>
                  {Math.round(signal.false_breakout.false_breakout_probability * 100)}%
                </span>
              </div>
              <div className="text-right">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Risk Assessment
                </span>
                <span className={`text-sm font-extrabold px-2.5 py-1 rounded border ${
                  signal.false_breakout.risk_label === 'CRITICAL' || signal.false_breakout.risk_label === 'HIGH'
                    ? 'bg-red-500/10 border-red-500/20 text-red-400'
                    : 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
                }`}>
                  {signal.false_breakout.risk_label} RISK
                </span>
              </div>
            </div>

            {/* Three Pillars Scores */}
            <div>
              <span className="text-xs font-bold text-slate-200 uppercase tracking-wider block mb-3">
                Risk Pillars Analysis (Higher = Riskier)
              </span>
              <div className="space-y-3 bg-slate-950/20 p-3 rounded border border-white/5">
                {/* Volume Weakness */}
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-400 font-medium">Volume Weakness Score</span>
                    <span className="font-extrabold text-slate-200">
                      {Math.round(signal.false_breakout.volume_weakness_score * 100)}%
                    </span>
                  </div>
                  <div className="h-2 w-full bg-slate-850 rounded overflow-hidden">
                    <div
                      style={{ width: `${signal.false_breakout.volume_weakness_score * 100}%` }}
                      className="bg-indigo-500 h-full rounded"
                    ></div>
                  </div>
                </div>

                {/* Volatility Instability */}
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-400 font-medium">Volatility Instability Score</span>
                    <span className="font-extrabold text-slate-200">
                      {Math.round(signal.false_breakout.volatility_instability_score * 100)}%
                    </span>
                  </div>
                  <div className="h-2 w-full bg-slate-850 rounded overflow-hidden">
                    <div
                      style={{ width: `${signal.false_breakout.volatility_instability_score * 100}%` }}
                      className="bg-indigo-500 h-full rounded"
                    ></div>
                  </div>
                </div>

                {/* Sentiment Contradiction */}
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-400 font-medium">Sentiment Contradiction Score</span>
                    <span className="font-extrabold text-slate-200">
                      {Math.round(signal.false_breakout.sentiment_contradiction_score * 100)}%
                    </span>
                  </div>
                  <div className="h-2 w-full bg-slate-850 rounded overflow-hidden">
                    <div
                      style={{ width: `${signal.false_breakout.sentiment_contradiction_score * 100}%` }}
                      className="bg-indigo-500 h-full rounded"
                    ></div>
                  </div>
                </div>
              </div>
            </div>

            {/* Risk flags */}
            <div>
              <span className="text-xs font-bold text-slate-200 uppercase tracking-wider block mb-2">
                Triggered Warning Flags
              </span>
              <div className="flex flex-wrap gap-2">
                {signal.false_breakout.risk_flags && signal.false_breakout.risk_flags.length > 0 && signal.false_breakout.risk_flags[0] !== 'none' ? (
                  signal.false_breakout.risk_flags.map((flag, idx) => (
                    <span key={idx} className="text-[10px] font-bold px-2 py-1 bg-red-950/40 text-red-400 border border-red-500/20 rounded">
                      ⚠️ {flag}
                    </span>
                  ))
                ) : (
                  <span className="text-[10px] font-bold px-2 py-1 bg-emerald-950/40 text-emerald-400 border border-emerald-500/20 rounded">
                    🛡️ No significant risk flags triggered.
                  </span>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Tab 4: Technicals */}
        {activeTab === 'tech' && (
          <div className="space-y-4">
            <span className="text-xs font-bold text-slate-200 uppercase tracking-wider block">
              Market Scanner Technical Indicators
            </span>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-950/40 p-3.5 rounded-lg border border-white/5">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Breakout Level
                </span>
                <span className="text-sm font-bold text-slate-200">
                  +{signal.breakout_pct.toFixed(2)}% above ${signal.resistance_level.toFixed(2)}
                </span>
              </div>
              <div className="bg-slate-950/40 p-3.5 rounded-lg border border-white/5">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Relative Strength Index (RSI)
                </span>
                <span className={`text-sm font-bold ${signal.rsi && signal.rsi >= 70 ? 'text-red-400' : 'text-slate-200'}`}>
                  {signal.rsi !== null ? signal.rsi.toFixed(1) : 'N/A'}
                </span>
              </div>
              <div className="bg-slate-950/40 p-3.5 rounded-lg border border-white/5">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Volume Ratio (20d Average)
                </span>
                <span className="text-sm font-bold text-slate-200">
                  {signal.volume_ratio.toFixed(2)}x (Average: 1.0x)
                </span>
              </div>
              <div className="bg-slate-950/40 p-3.5 rounded-lg border border-white/5">
                <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
                  Technical Momentum Score
                </span>
                <span className="text-sm font-bold text-slate-200">
                  {(signal.momentum_score * 100).toFixed(0)}% / 100%
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Tab 5: Outcomes */}
        {activeTab === 'outcome' && (
          <div className="space-y-4">
            {signal.outcome ? (
              // Outcome already registered
              <div className="bg-slate-950/50 p-5 rounded-lg border border-white/5 text-center space-y-4">
                <div className="flex justify-center">
                  {signal.outcome.was_correct ? (
                    <div className="h-12 w-12 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 rounded-full flex items-center justify-center">
                      <CheckCircle className="h-6 w-6 text-glow-green" />
                    </div>
                  ) : (
                    <div className="h-12 w-12 bg-red-500/10 border border-red-500/20 text-red-400 rounded-full flex items-center justify-center">
                      <XCircle className="h-6 w-6 text-glow-red" />
                    </div>
                  )}
                </div>
                
                <div>
                  <h4 className="text-base font-extrabold text-slate-100">
                    Breakout Outcome: {signal.outcome.was_correct ? 'VALIDATED BREAKOUT' : 'FALSE BREAKOUT/BULL TRAP'}
                  </h4>
                  <p className="text-xs text-slate-400 mt-1">
                    Recorded to the Adaptive Confidence Optimizer central store.
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-4 bg-slate-950/80 p-3 rounded border border-white/5 max-w-sm mx-auto text-left">
                  <div>
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Price at signal</span>
                    <span className="text-xs font-bold text-slate-200">${signal.outcome.price_at_signal.toFixed(2)}</span>
                  </div>
                  <div>
                    <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Actual move %</span>
                    <span className={`text-xs font-bold flex items-center gap-0.5 ${
                      signal.outcome.actual_move_pct && signal.outcome.actual_move_pct > 0
                        ? 'text-emerald-400'
                        : 'text-red-400'
                    }`}>
                      {signal.outcome.actual_move_pct && signal.outcome.actual_move_pct > 0 ? (
                        <TrendingUp className="h-3 w-3" />
                      ) : (
                        <TrendingDown className="h-3 w-3" />
                      )}
                      {signal.outcome.actual_move_pct !== null
                        ? `${signal.outcome.actual_move_pct.toFixed(2)}%`
                        : 'N/A'}
                    </span>
                  </div>
                </div>
              </div>
            ) : (
              // Outcomes not yet registered - Form to register
              <div className="bg-slate-950/40 p-4 rounded-lg border border-white/5">
                <span className="text-xs font-bold text-slate-200 uppercase tracking-wider block mb-1">
                  Optimize System Confidence
                </span>
                <p className="text-[10px] text-slate-400 mb-4 leading-relaxed">
                  Help train the **Adaptive Confidence Optimizer**. Submit whether the market action validated this breakout or if it rejected into a false breakout.
                </p>

                <form onSubmit={handleOutcomeSubmit} className="space-y-4">
                  {/* Select Correct/Incorrect */}
                  <div className="grid grid-cols-2 gap-3">
                    <button
                      type="button"
                      onClick={() => setWasCorrect(true)}
                      className={`p-3 rounded-lg border flex flex-col items-center justify-center gap-1.5 transition-all cursor-pointer ${
                        wasCorrect === true
                          ? 'border-emerald-500 bg-emerald-500/10 text-emerald-400 text-glow-green shadow-lg shadow-emerald-500/5'
                          : 'border-white/5 bg-slate-950 text-slate-400 hover:text-slate-200 hover:border-white/10'
                      }`}
                    >
                      <CheckCircle className="h-5 w-5" />
                      <span className="text-xs font-bold">Validated Breakout</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => setWasCorrect(false)}
                      className={`p-3 rounded-lg border flex flex-col items-center justify-center gap-1.5 transition-all cursor-pointer ${
                        wasCorrect === false
                          ? 'border-red-500 bg-red-500/10 text-red-400 text-glow-red shadow-lg shadow-red-500/5'
                          : 'border-white/5 bg-slate-950 text-slate-400 hover:text-slate-200 hover:border-white/10'
                      }`}
                    >
                      <XCircle className="h-5 w-5" />
                      <span className="text-xs font-bold">False Breakout</span>
                    </button>
                  </div>

                  {/* Move % input */}
                  <div>
                    <label className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold block mb-1.5">
                      Actual Move Percentage (Optional)
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      placeholder="e.g. 3.42 or -2.15"
                      value={actualMovePct}
                      onChange={e => setActualMovePct(e.target.value)}
                      className="bg-slate-950 border border-white/10 rounded px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500/50 w-full"
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={wasCorrect === null || isSubmittingOutcome}
                    className={`w-full py-2 rounded text-xs font-bold transition-all flex items-center justify-center gap-1.5 border ${
                      wasCorrect === null || isSubmittingOutcome
                        ? 'bg-slate-800 text-slate-500 border-white/5 cursor-not-allowed'
                        : 'bg-blue-600 hover:bg-blue-500 border-blue-400/20 text-white shadow-lg cursor-pointer'
                    }`}
                  >
                    Submit RL Feedback
                  </button>
                </form>
              </div>
            )}
          </div>
        )}
      </div>

      {/* ─── Detail Footer ─── */}
      <div className="border-t border-white/5 pt-3 text-[10px] text-slate-500 flex items-center gap-1.5">
        <Cpu className="h-3.5 w-3.5 text-slate-400" />
        AMIA Orchestration: Market Scanner → Sentiment Intelligence + False Breakout Risk (parallel) → Optimizer → Explainability
      </div>
    </div>
  );
}
