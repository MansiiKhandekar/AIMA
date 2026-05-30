'use client';

import React from 'react';
import { ArrowUpRight, TrendingUp, AlertTriangle, MessageCircle, RefreshCw } from 'lucide-react';
import { BreakoutSignal } from '../types';

interface SignalCardProps {
  signal: BreakoutSignal;
  isSelected: boolean;
  onSelect: () => void;
}

export default function SignalCard({ signal, isSelected, onSelect }: SignalCardProps) {
  // Format detected_at time
  const formatTime = (timeStr: string) => {
    try {
      const date = new Date(timeStr);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ' ' + date.toLocaleDateString([], { month: 'short', day: 'numeric' });
    } catch {
      return timeStr;
    }
  };

  const getRiskColor = (label: string) => {
    switch (label.toUpperCase()) {
      case 'CRITICAL':
        return 'text-red-400 border-red-500/30 bg-red-500/10 text-glow-red';
      case 'HIGH':
        return 'text-orange-400 border-orange-500/30 bg-orange-500/10';
      case 'MEDIUM':
        return 'text-amber-400 border-amber-500/30 bg-amber-500/10';
      case 'LOW':
        return 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10 text-glow-green';
      default:
        return 'text-slate-400 border-slate-500/30 bg-slate-500/10';
    }
  };

  const getSentimentColor = (label: string) => {
    switch (label.toUpperCase()) {
      case 'BULLISH':
        return 'text-emerald-400 bg-emerald-500/5 border-emerald-500/10';
      case 'BEARISH':
        return 'text-red-400 bg-red-500/5 border-red-500/10';
      case 'MIXED':
        return 'text-purple-400 bg-purple-500/5 border-purple-500/10';
      default:
        return 'text-slate-400 bg-slate-500/5 border-white/5';
    }
  };

  const finalConfPct = Math.round(signal.final_confidence * 100);

  return (
    <div
      onClick={onSelect}
      className={`glass-panel p-4 rounded-xl border transition-card cursor-pointer flex flex-col justify-between ${
        isSelected
          ? 'border-blue-500 bg-slate-900 shadow-lg shadow-blue-500/10 scale-[1.01]'
          : signal.status === 'invalidated'
          ? 'border-red-500/20 bg-slate-950/20 opacity-60 hover:opacity-80'
          : 'border-white/5 hover:border-white/10 hover:bg-slate-900/30'
      }`}
    >
      <div>
        {/* Top Header Row */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <span className="text-base font-extrabold tracking-tight text-white">{signal.ticker}</span>
            <span className="text-[10px] text-slate-500 font-semibold">{formatTime(signal.detected_at)}</span>
          </div>

          <div className="flex items-center gap-1.5">
            {/* Status Badge */}
            <span
              className={`text-[8px] px-1.5 py-0.5 rounded-full font-bold uppercase tracking-wider ${
                signal.status === 'active'
                  ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                  : signal.status === 'invalidated'
                  ? 'bg-red-500/10 text-red-400 border border-red-500/20'
                  : 'bg-slate-800 text-slate-400 border border-white/5'
              }`}
            >
              {signal.status}
            </span>
          </div>
        </div>

        {/* Technical Stats row */}
        {(() => {
          const breakout = signal.breakout_pct ?? 0;
          const ratio = signal.volume_ratio ?? 1;
          const price = signal.current_price ?? 0;
          const resistance = signal.resistance_level ?? (breakout ? price / (1 + breakout / 100) : price);
          
          return (
            <div className="grid grid-cols-2 gap-x-2 gap-y-1 bg-slate-950/40 p-2.5 rounded-lg border border-white/5 mb-3">
              <div>
                <span className="text-[9px] text-slate-500 uppercase tracking-wider block font-medium">Breakout %</span>
                <span className="text-xs font-bold text-slate-200 flex items-center gap-0.5">
                  <TrendingUp className="h-3 w-3 text-emerald-400" />
                  +{breakout.toFixed(2)}%
                </span>
              </div>
              <div>
                <span className="text-[9px] text-slate-500 uppercase tracking-wider block font-medium">Vol Ratio</span>
                <span className={`text-xs font-bold ${ratio >= 2.0 ? 'text-emerald-400 text-glow-green' : 'text-slate-200'}`}>
                  {ratio.toFixed(2)}x
                </span>
              </div>
              <div>
                <span className="text-[9px] text-slate-500 uppercase tracking-wider block font-medium">Current Price</span>
                <span className="text-xs font-bold text-slate-200">${price.toFixed(2)}</span>
              </div>
              <div>
                <span className="text-[9px] text-slate-500 uppercase tracking-wider block font-medium">Resistance</span>
                <span className="text-xs font-bold text-slate-400">${resistance.toFixed(2)}</span>
              </div>
            </div>
          );
        })()}
      </div>

      {/* Footer Metrics Row */}
      <div className="flex items-center justify-between border-t border-white/5 pt-3">
        <div className="flex items-center gap-2">
          {/* Sentiment Badge */}
          <span className={`text-[9px] font-extrabold px-2 py-0.5 rounded border ${getSentimentColor(signal.sentiment_label)}`}>
            {signal.sentiment_label}
          </span>
          
          {/* Risk Badge */}
          <span className={`text-[9px] font-extrabold px-2 py-0.5 rounded border ${getRiskColor(signal.risk_label)}`}>
            {signal.risk_label} RISK
          </span>
        </div>

        {/* Final Confidence Indicator */}
        <div className="flex items-center gap-1.5" title="Final Confidence calculated by the Multi-Agent Optimizer">
          <span className="text-[9px] text-slate-500 uppercase tracking-wider font-semibold">Confidence</span>
          <span className={`text-xs font-extrabold ${
            finalConfPct >= 80
              ? 'text-blue-400 text-glow-blue'
              : finalConfPct >= 60
              ? 'text-indigo-400'
              : 'text-slate-400'
          }`}>
            {finalConfPct}%
          </span>
        </div>
      </div>
    </div>
  );
}
