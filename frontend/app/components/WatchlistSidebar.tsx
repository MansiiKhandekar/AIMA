'use client';

import React, { useState, useEffect } from 'react';
import { Plus, Trash2, ShieldAlert, Sparkles, TrendingUp, Cpu, X, Eye } from 'lucide-react';
import { api } from '../api';
import { WatchlistItem } from '../types';

interface WatchlistSidebarProps {
  onRefreshSignals: () => void;
}

export default function WatchlistSidebar({ onRefreshSignals }: WatchlistSidebarProps) {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [newTicker, setNewTicker] = useState('');
  const [newSector, setNewSector] = useState('Technology');
  
  // Quick Analyzer State
  const [analyzerTicker, setAnalyzerTicker] = useState('');
  const [analyzerResult, setAnalyzerResult] = useState<any | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analyzerError, setAnalyzerError] = useState<string | null>(null);

  const loadWatchlist = async () => {
    try {
      const data = await api.getWatchlist();
      setWatchlist(data);
    } catch (err) {
      console.error('Failed to load watchlist:', err);
    }
  };

  useEffect(() => {
    loadWatchlist();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTicker.trim()) return;
    try {
      await api.addToWatchlist(newTicker.trim().toUpperCase(), newSector);
      setNewTicker('');
      loadWatchlist();
      onRefreshSignals();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to add ticker');
    }
  };

  const handleRemove = async (ticker: string) => {
    try {
      await api.removeFromWatchlist(ticker);
      loadWatchlist();
      onRefreshSignals();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to remove ticker');
    }
  };

  const handleQuickAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!analyzerTicker.trim()) return;
    setIsAnalyzing(true);
    setAnalyzerResult(null);
    setAnalyzerError(null);
    try {
      const result = await api.analyzeStock(analyzerTicker.trim().toUpperCase());
      setAnalyzerResult(result);
    } catch (err) {
      setAnalyzerError(err instanceof Error ? err.message : 'Analysis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="flex flex-col gap-6 h-full">
      {/* ─── Watchlist Manager ─── */}
      <div className="glass-panel p-5 rounded-xl border border-white/5 bg-slate-900/40">
        <h2 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2 mb-4">
          <Eye className="h-4 w-4 text-blue-400" />
          Watchlist Manager
        </h2>

        {/* Add Ticker Form */}
        <form onSubmit={handleAdd} className="flex flex-col gap-2.5 mb-5">
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="e.g. AAPL, NVDA"
              value={newTicker}
              onChange={e => setNewTicker(e.target.value)}
              className="bg-slate-950 border border-white/10 rounded px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500/50 w-full uppercase font-semibold"
            />
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-500 text-white rounded px-3 py-1.5 font-bold text-xs transition-colors cursor-pointer flex items-center justify-center border border-blue-400/20"
            >
              <Plus className="h-4 w-4" />
            </button>
          </div>
          <select
            value={newSector}
            onChange={e => setNewSector(e.target.value)}
            className="bg-slate-950 border border-white/10 rounded px-2 py-1.5 text-[11px] text-slate-300 focus:outline-none focus:border-blue-500/50"
          >
            <option value="Technology">Technology</option>
            <option value="Consumer Cyclical">Consumer Cyclical</option>
            <option value="Automotive">Automotive</option>
            <option value="Communication Services">Communication</option>
            <option value="Financial Services">Financial Services</option>
            <option value="Healthcare">Healthcare</option>
            <option value="Energy">Energy</option>
          </select>
        </form>

        {/* Watchlist Items */}
        <div className="flex flex-col gap-2 max-h-64 overflow-y-auto pr-1">
          {watchlist.filter(item => item.is_active).length === 0 ? (
            <p className="text-xs text-slate-500 text-center py-4">No active tickers monitored.</p>
          ) : (
            watchlist
              .filter(item => item.is_active)
              .map(item => (
                <div
                  key={item.id}
                  className="flex items-center justify-between p-2 rounded bg-slate-950/30 border border-white/5 hover:border-white/10 transition-colors"
                >
                  <div>
                    <span className="text-xs font-bold text-slate-100">{item.ticker}</span>
                    {item.sector && (
                      <span className="ml-2 text-[9px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-400 border border-white/5">
                        {item.sector}
                      </span>
                    )}
                  </div>
                  <button
                    onClick={() => handleRemove(item.ticker)}
                    className="text-slate-500 hover:text-red-400 p-1 rounded hover:bg-red-500/10 transition-colors cursor-pointer"
                    title="Remove Ticker"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))
          )}
        </div>
      </div>

      {/* ─── On-Demand Scanner ─── */}
      <div className="glass-panel p-5 rounded-xl border border-white/5 bg-slate-900/40 relative overflow-hidden">
        <div className="absolute top-0 right-0 h-24 w-24 bg-gradient-to-br from-indigo-500/10 to-blue-500/0 rounded-full blur-2xl"></div>
        
        <h2 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2 mb-4">
          <Cpu className="h-4 w-4 text-indigo-400" />
          On-Demand Scanner
        </h2>
        
        <p className="text-[11px] text-slate-400 mb-4 leading-relaxed">
          Instantly run the **Market Scanner Agent** technical breakout checks for an individual stock ticker.
        </p>

        {/* Analyzer Form */}
        <form onSubmit={handleQuickAnalyze} className="flex gap-2 mb-4">
          <input
            type="text"
            placeholder="e.g. MSFT, RELIANCE.NS"
            value={analyzerTicker}
            onChange={e => setAnalyzerTicker(e.target.value)}
            className="bg-slate-950 border border-white/10 rounded px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500/50 w-full uppercase font-semibold"
          />
          <button
            type="submit"
            disabled={isAnalyzing}
            className="bg-indigo-600 hover:bg-indigo-500 text-white rounded px-4 py-1.5 font-bold text-xs transition-colors cursor-pointer flex items-center justify-center border border-indigo-400/20 whitespace-nowrap"
          >
            {isAnalyzing ? 'Analyzing...' : 'Analyze'}
          </button>
        </form>

        {/* Analyzer Result Display */}
        {analyzerError && (
          <div className="p-3 rounded bg-red-950/20 border border-red-500/20 flex gap-2 items-start">
            <ShieldAlert className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
            <p className="text-[10px] text-red-300 leading-normal">{analyzerError}</p>
          </div>
        )}

        {analyzerResult && (
          <div className="p-3 rounded bg-slate-950/50 border border-white/5 relative">
            <button
              onClick={() => setAnalyzerResult(null)}
              className="absolute top-1.5 right-1.5 text-slate-500 hover:text-slate-300 p-0.5 rounded cursor-pointer"
            >
              <X className="h-3 w-3" />
            </button>

            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-extrabold text-slate-200">{analyzerResult.ticker}</span>
              <span
                className={`text-[9px] px-1.5 py-0.5 rounded font-extrabold border ${
                  analyzerResult.breakout_detected
                    ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
                    : 'bg-slate-800 border-white/5 text-slate-400'
                }`}
              >
                {analyzerResult.breakout_detected ? 'BREAKOUT DETECTED' : 'NO BREAKOUT'}
              </span>
            </div>

            {analyzerResult.breakout_detected && (
              <div className="grid grid-cols-2 gap-2 mb-2 bg-slate-950/80 p-2 rounded border border-white/5">
                <div>
                  <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Scan Score</span>
                  <span className="text-xs font-bold text-slate-100">{analyzerResult.confidence_score}%</span>
                </div>
                <div>
                  <span className="text-[9px] text-slate-500 uppercase tracking-wider block">Momentum</span>
                  <span className={`text-xs font-bold capitalize ${
                    analyzerResult.momentum_strength === 'strong'
                      ? 'text-emerald-400'
                      : analyzerResult.momentum_strength === 'medium'
                      ? 'text-amber-400'
                      : 'text-red-400'
                  }`}>
                    {analyzerResult.momentum_strength}
                  </span>
                </div>
              </div>
            )}

            <p className="text-[10px] text-slate-300 leading-normal">{analyzerResult.summary}</p>
          </div>
        )}
      </div>
    </div>
  );
}
