'use client';

import React, { useState, useEffect } from 'react';
import { Play, Activity, Clock, Award, Target, CheckCircle2, ShieldAlert } from 'lucide-react';
import { api } from '../api';
import { PipelineStatus } from '../types';

interface HeaderProps {
  onRefreshSignals: () => void;
}

export default function Header({ onRefreshSignals }: HeaderProps) {
  const [status, setStatus] = useState<PipelineStatus>({
    is_running: false,
    last_run_at: null,
    last_run_id: null,
  });
  const [accuracy, setAccuracy] = useState<number | null>(null);
  const [watchlistCount, setWatchlistCount] = useState<number>(0);
  const [isTriggering, setIsTriggering] = useState(false);
  const [activeWeightsVersion, setActiveWeightsVersion] = useState<string>('Loading...');

  const fetchStats = async () => {
    try {
      const statusRes = await api.getPipelineStatus();
      setStatus(statusRes);

      const summaryRes = await api.getAnalyticsSummary();
      setAccuracy(summaryRes.overall_accuracy);

      const watchlistRes = await api.getWatchlist();
      setWatchlistCount(watchlistRes.filter(w => w.is_active).length);

      const weightsRes = await api.getActiveWeights();
      if (weightsRes) {
        setActiveWeightsVersion(weightsRes.version.split('-')[0]);
      } else {
        setActiveWeightsVersion('None Active');
      }
    } catch (err) {
      console.error('Failed to load header statistics:', err);
    }
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 10000); // refresh stats every 10s
    return () => clearInterval(interval);
  }, []);

  const triggerScan = async () => {
    if (status.is_running || isTriggering) return;
    setIsTriggering(true);
    try {
      await api.triggerPipelineRun();
      // Instantly set running in local UI
      setStatus(prev => ({ ...prev, is_running: true }));
      
      // Poll until finished
      let attempts = 0;
      const poll = setInterval(async () => {
        attempts++;
        try {
          const check = await api.getPipelineStatus();
          if (!check.is_running || attempts > 20) {
            clearInterval(poll);
            setIsTriggering(false);
            fetchStats();
            onRefreshSignals();
          }
        } catch {
          clearInterval(poll);
          setIsTriggering(false);
        }
      }, 3000);
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to trigger pipeline');
      setIsTriggering(false);
    }
  };

  return (
    <header className="glass-panel border-b border-white/5 px-6 py-4 flex flex-col md:flex-row items-center justify-between gap-4 sticky top-0 z-40">
      {/* Title & Brand */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <div className="absolute -inset-1 bg-gradient-to-r from-blue-500 to-indigo-500 rounded-lg blur opacity-40 animate-pulse"></div>
          <div className="relative h-10 w-10 rounded-lg bg-slate-900 border border-blue-500/20 flex items-center justify-center">
            <Activity className="h-5 w-5 text-blue-400" />
          </div>
        </div>
        <div>
          <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-100 to-slate-400 bg-clip-text text-transparent flex items-center gap-2">
            AMIA <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400">v1.0.0</span>
          </h1>
          <p className="text-xs text-slate-400 font-medium">Autonomous Market Intelligence Agent</p>
        </div>
      </div>

      {/* Real-time Stats Widget Row */}
      <div className="flex flex-wrap items-center gap-3 md:gap-4">
        {/* Accuracy Stat */}
        <div className="glass-panel px-3 py-2 rounded-lg flex items-center gap-2.5 bg-slate-950/20 border border-white/5">
          <div className="h-7 w-7 rounded-md bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center">
            <Target className="h-4 w-4 text-emerald-400" />
          </div>
          <div>
            <div className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Overall Accuracy</div>
            <div className="text-sm font-bold text-emerald-400 text-glow-green">
              {accuracy !== null ? `${(accuracy * 100).toFixed(1)}%` : 'N/A'}
            </div>
          </div>
        </div>

        {/* Watchlist Count Stat */}
        <div className="glass-panel px-3 py-2 rounded-lg flex items-center gap-2.5 bg-slate-950/20 border border-white/5">
          <div className="h-7 w-7 rounded-md bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center">
            <Clock className="h-4 w-4 text-indigo-400" />
          </div>
          <div>
            <div className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Monitored Watchlist</div>
            <div className="text-sm font-bold text-slate-100">{watchlistCount} Tickers</div>
          </div>
        </div>

        {/* Active Weight Version */}
        <div className="glass-panel px-3 py-2 rounded-lg flex items-center gap-2.5 bg-slate-950/20 border border-white/5 hidden sm:flex">
          <div className="h-7 w-7 rounded-md bg-purple-500/10 border border-purple-500/20 flex items-center justify-center">
            <Award className="h-4 w-4 text-purple-400" />
          </div>
          <div>
            <div className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Optimizer Version</div>
            <div className="text-sm font-bold text-purple-400 text-glow-purple">{activeWeightsVersion}</div>
          </div>
        </div>

        {/* Pipeline Status Indicator */}
        <div className="flex items-center gap-3 glass-panel px-4 py-1.5 rounded-lg border border-white/5 bg-slate-950/40">
          <div className="flex items-center gap-2">
            <span className="relative flex h-2 w-2">
              <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${status.is_running ? 'bg-amber-400' : 'bg-emerald-400'}`}></span>
              <span className={`relative inline-flex rounded-full h-2 w-2 ${status.is_running ? 'bg-amber-400' : 'bg-emerald-400'}`}></span>
            </span>
            <span className={`text-xs font-semibold ${status.is_running ? 'text-amber-400' : 'text-emerald-400'}`}>
              {status.is_running ? 'SCANNING MARKETS...' : 'SYSTEM IDLE'}
            </span>
          </div>

          <button
            onClick={triggerScan}
            disabled={status.is_running || isTriggering}
            className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs font-bold transition-all ${
              status.is_running || isTriggering
                ? 'bg-slate-800 text-slate-500 cursor-not-allowed border border-white/5'
                : 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-500/10 hover:shadow-blue-500/20 hover:scale-105 active:scale-95 cursor-pointer border border-blue-400/20'
            }`}
          >
            <Play className={`h-3 w-3 ${status.is_running ? 'animate-spin' : ''}`} />
            Run Scan
          </button>
        </div>
      </div>
    </header>
  );
}
