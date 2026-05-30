'use client';

import React, { useState, useEffect } from 'react';
import {
  TrendingUp,
  Search,
  Filter,
  Layers,
  ChevronDown,
  RefreshCw,
  Cpu,
  BarChart2,
  Info,
  SlidersHorizontal,
} from 'lucide-react';
import { api } from './api';
import { BreakoutSignal } from './types';
import Header from './components/Header';
import WatchlistSidebar from './components/WatchlistSidebar';
import SignalCard from './components/SignalCard';
import SignalDetail from './components/SignalDetail';
import AnalyticsDashboard from './components/AnalyticsDashboard';

type MainViewType = 'signals' | 'analytics';

export default function Home() {
  const [view, setView] = useState<MainViewType>('signals');
  const [signals, setSignals] = useState<BreakoutSignal[]>([]);
  const [selectedSignalId, setSelectedSignalId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Search & Filter State
  const [search, setSearch] = useState('');
  const [sentimentFilter, setSentimentFilter] = useState('ALL');
  const [riskFilter, setRiskFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('active'); // active, expired, invalidated, ALL
  const [sortBy, setSortBy] = useState('final_confidence'); // final_confidence, false_breakout_probability, breakout_pct, volume_ratio

  const loadSignals = async () => {
    setIsLoading(true);
    setError(null);
    try {
      // Fetch latest live signals
      const data = await api.getLiveSignals(50);
      setSignals(data);
      if (data.length > 0 && !selectedSignalId) {
        setSelectedSignalId(data[0].id);
      }
    } catch (err) {
      setError('Connection to backend could not be established. Make sure your FastAPI server is running at http://localhost:8000.');
      console.error('Failed to load signals:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadSignals();
    // Poll signals every 12 seconds for real-time dashboard feel
    const timer = setInterval(loadSignals, 12000);
    return () => clearInterval(timer);
  }, []);

  // Filter and Sort implementation
  const filteredSignals = signals
    .filter(sig => {
      // Search ticker
      if (search && !sig.ticker.toLowerCase().includes(search.toLowerCase())) return false;
      // Sentiment
      if (sentimentFilter !== 'ALL' && sig.sentiment_label.toUpperCase() !== sentimentFilter) return false;
      // Risk
      if (riskFilter !== 'ALL' && sig.risk_label.toUpperCase() !== riskFilter) return false;
      // Status
      if (statusFilter !== 'ALL' && sig.status !== statusFilter) return false;
      return true;
    })
    .sort((a, b) => {
      if (sortBy === 'final_confidence') return b.final_confidence - a.final_confidence;
      if (sortBy === 'false_breakout_probability') return b.false_breakout_probability - a.false_breakout_probability;
      if (sortBy === 'breakout_pct') return b.breakout_pct - a.breakout_pct;
      if (sortBy === 'volume_ratio') return b.volume_ratio - a.volume_ratio;
      return 0;
    });

  return (
    <div className="min-h-screen bg-[#030712] text-slate-100 flex flex-col font-sans selection:bg-blue-500/30 selection:text-blue-200">
      {/* Dynamic Header */}
      <Header onRefreshSignals={loadSignals} />

      {/* Main Container */}
      <div className="flex-1 max-w-8xl w-full mx-auto p-4 lg:p-6 flex flex-col gap-6">
        
        {/* Navigation Tabs */}
        <div className="flex justify-between items-center border-b border-white/5 pb-2">
          <div className="flex gap-2">
            <button
              onClick={() => setView('signals')}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-extrabold transition-all cursor-pointer ${
                view === 'signals'
                  ? 'bg-blue-600/10 border border-blue-500/30 text-blue-400 shadow-md shadow-blue-500/5'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-white/[0.02] border border-transparent'
              }`}
            >
              <Cpu className="h-4 w-4" />
              Live Breakout Hub
            </button>
            <button
              onClick={() => setView('analytics')}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-extrabold transition-all cursor-pointer ${
                view === 'analytics'
                  ? 'bg-blue-600/10 border border-blue-500/30 text-blue-400 shadow-md shadow-blue-500/5'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-white/[0.02] border border-transparent'
              }`}
            >
              <BarChart2 className="h-4 w-4" />
              Adaptive Weight Optimizer
            </button>
          </div>

          {/* Quick manual refresh */}
          {view === 'signals' && (
            <button
              onClick={loadSignals}
              disabled={isLoading}
              className="text-xs text-slate-400 hover:text-white flex items-center gap-1.5 px-3 py-1.5 rounded bg-slate-900 border border-white/5 hover:border-white/10 transition-all cursor-pointer"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${isLoading ? 'animate-spin' : ''}`} />
              Refresh Signals
            </button>
          )}
        </div>

        {/* ─── Render View: Breakout Signals Hub ─── */}
        {view === 'signals' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            
            {/* Watchlist & Stock Scanner Column (Left, size 3) */}
            <div className="lg:col-span-3">
              <WatchlistSidebar onRefreshSignals={loadSignals} />
            </div>

            {/* Main Content Workspace Column (Right, size 9) */}
            <div className="lg:col-span-9 flex flex-col gap-6">
              
              {/* Search & Filters Panel */}
              <div className="glass-panel p-4 rounded-xl border border-white/5 bg-slate-900/40 space-y-4">
                <div className="flex flex-col md:flex-row gap-3">
                  
                  {/* Search ticker */}
                  <div className="relative w-full md:w-64">
                    <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      placeholder="Search ticker..."
                      value={search}
                      onChange={e => setSearch(e.target.value)}
                      className="bg-slate-950 border border-white/10 rounded px-9 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500/50 w-full"
                    />
                  </div>

                  {/* Filter Selects */}
                  <div className="flex flex-wrap gap-2.5 flex-1">
                    {/* Status */}
                    <div className="flex items-center gap-1.5">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Status</span>
                      <select
                        value={statusFilter}
                        onChange={e => setStatusFilter(e.target.value)}
                        className="bg-slate-950 border border-white/10 rounded px-2.5 py-1.5 text-[11px] text-slate-300 focus:outline-none"
                      >
                        <option value="active">Active</option>
                        <option value="expired">Expired</option>
                        <option value="invalidated">Invalidated</option>
                        <option value="ALL">All Statuses</option>
                      </select>
                    </div>

                    {/* Sentiment */}
                    <div className="flex items-center gap-1.5">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Sentiment</span>
                      <select
                        value={sentimentFilter}
                        onChange={e => setSentimentFilter(e.target.value)}
                        className="bg-slate-950 border border-white/10 rounded px-2.5 py-1.5 text-[11px] text-slate-300 focus:outline-none"
                      >
                        <option value="ALL">All Sentiments</option>
                        <option value="BULLISH">Bullish</option>
                        <option value="BEARISH">Bearish</option>
                        <option value="NEUTRAL">Neutral</option>
                        <option value="MIXED">Mixed</option>
                      </select>
                    </div>

                    {/* Risk */}
                    <div className="flex items-center gap-1.5">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Risk</span>
                      <select
                        value={riskFilter}
                        onChange={e => setRiskFilter(e.target.value)}
                        className="bg-slate-950 border border-white/10 rounded px-2.5 py-1.5 text-[11px] text-slate-300 focus:outline-none"
                      >
                        <option value="ALL">All Risks</option>
                        <option value="LOW">Low</option>
                        <option value="MEDIUM">Medium</option>
                        <option value="HIGH">High</option>
                        <option value="CRITICAL">Critical</option>
                      </select>
                    </div>

                    {/* Sort By */}
                    <div className="flex items-center gap-1.5 ml-auto">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold flex items-center gap-1">
                        <SlidersHorizontal className="h-3 w-3" /> Sort
                      </span>
                      <select
                        value={sortBy}
                        onChange={e => setSortBy(e.target.value)}
                        className="bg-slate-950 border border-white/10 rounded px-2.5 py-1.5 text-[11px] text-slate-300 focus:outline-none"
                      >
                        <option value="final_confidence">Highest Confidence</option>
                        <option value="false_breakout_probability">False Breakout Risk</option>
                        <option value="breakout_pct">Breakout %</option>
                        <option value="volume_ratio">Volume Ratio</option>
                      </select>
                    </div>
                  </div>

                </div>
              </div>

              {/* Signals Grid & Detail View */}
              {error && (
                <div className="glass-panel p-6 rounded-xl border border-red-500/20 bg-red-950/15 text-center flex flex-col items-center justify-center gap-3">
                  <Info className="h-8 w-8 text-red-400" />
                  <p className="text-sm font-bold text-red-300">Backend Server Offline</p>
                  <p className="text-xs text-slate-400 max-w-md">{error}</p>
                </div>
              )}

              {!error && (
                <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
                  
                  {/* Left Column: Signals Grid (size 6 or 12 depending on selection) */}
                  <div className={`${selectedSignalId ? 'xl:col-span-6' : 'xl:col-span-12'} grid grid-cols-1 sm:grid-cols-2 gap-4 max-h-[750px] overflow-y-auto pr-1.5`}>
                    {filteredSignals.length === 0 ? (
                      <div className="col-span-full glass-panel p-12 rounded-xl text-center border border-white/5 bg-slate-950/20 text-slate-500 text-xs italic">
                        No breakout signals found matching filters.
                      </div>
                    ) : (
                      filteredSignals.map(sig => (
                        <SignalCard
                          key={sig.id}
                          signal={sig}
                          isSelected={selectedSignalId === sig.id}
                          onSelect={() => setSelectedSignalId(sig.id)}
                        />
                      ))
                    )}
                  </div>

                  {/* Right Column: Signal Deep Dive Details (size 6) */}
                  {selectedSignalId && (
                    <div className="xl:col-span-6 h-[750px]">
                      <SignalDetail
                        signalId={selectedSignalId}
                        onRefreshList={loadSignals}
                      />
                    </div>
                  )}

                </div>
              )}

            </div>
          </div>
        )}

        {/* ─── Render View: Optimizer & Calibration Analytics ─── */}
        {view === 'analytics' && (
          <div className="animate-fade-in">
            <AnalyticsDashboard />
          </div>
        )}

      </div>
    </div>
  );
}
