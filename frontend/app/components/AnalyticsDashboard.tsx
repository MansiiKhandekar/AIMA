'use client';

import React, { useState, useEffect } from 'react';
import { Award, RefreshCw, BarChart2, ShieldCheck, History, Info, Zap } from 'lucide-react';
import { api } from '../api';
import { ConfidenceWeight } from '../types';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  AreaChart,
  Area,
} from 'recharts';

export default function AnalyticsDashboard() {
  const [activeWeights, setActiveWeights] = useState<ConfidenceWeight | null>(null);
  const [history, setHistory] = useState<ConfidenceWeight[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAnalytics = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const active = await api.getActiveWeights();
      setActiveWeights(active);

      const hist = await api.getWeightsHistory(5);
      // Reverse history so it runs chronological (oldest to newest)
      setHistory(hist.reverse());
    } catch (err) {
      setError('Failed to retrieve optimizer logs.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  if (isLoading) {
    return (
      <div className="glass-panel p-8 rounded-xl border border-white/5 bg-slate-900/40 h-full flex flex-col items-center justify-center gap-3">
        <div className="h-8 w-8 rounded-full border-2 border-indigo-500 border-t-transparent animate-spin"></div>
        <p className="text-xs text-slate-400 font-medium">Fetching optimizer logs and calibration models...</p>
      </div>
    );
  }

  if (error || !activeWeights) {
    return (
      <div className="glass-panel p-8 rounded-xl border border-white/5 bg-slate-900/40 h-full flex flex-col items-center justify-center gap-2">
        <Info className="h-8 w-8 text-indigo-400" />
        <p className="text-sm font-bold text-slate-300">Calibration Statistics Idle</p>
        <p className="text-xs text-slate-500">Run a pipeline execution first to initialize weight logs.</p>
      </div>
    );
  }

  // Convert weights data for recharts
  const chartData = [
    { name: 'Volume Weight', value: Math.round(activeWeights.volume_weight * 100), color: '#3b82f6' },
    { name: 'Momentum Weight', value: Math.round(activeWeights.momentum_weight * 100), color: '#6366f1' },
    { name: 'Sentiment Weight', value: Math.round(activeWeights.sentiment_weight * 100), color: '#a855f7' },
    { name: 'False Breakout Weight', value: Math.round(activeWeights.false_breakout_weight * 100), color: '#ec4899' },
  ];

  // Convert history data for area chart
  const historyData = history.map(w => ({
    version: w.version.split('-')[0].replace('v', ''),
    Volume: Math.round(w.volume_weight * 100),
    Momentum: Math.round(w.momentum_weight * 100),
    Sentiment: Math.round(w.sentiment_weight * 100),
    'False Breakout': Math.round(w.false_breakout_weight * 100),
    Accuracy: Math.round(w.accuracy_on_fit * 100),
  }));

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
      {/* ─── Column 1: Active Optimizer Configuration ─── */}
      <div className="glass-panel p-5 rounded-xl border border-white/5 bg-slate-900/40 space-y-6">
        <div className="flex items-center justify-between border-b border-white/5 pb-3">
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
            <Award className="h-4.5 w-4.5 text-blue-400" />
            Active Confidence Weights
          </h3>
          <span className="text-[10px] font-extrabold px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400">
            {activeWeights.version}
          </span>
        </div>

        {/* Weights Breakdown with bars */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
          <div className="space-y-4">
            {chartData.map((item, idx) => (
              <div key={idx} className="space-y-1.5">
                <div className="flex justify-between text-xs">
                  <span className="text-slate-400 font-medium">{item.name}</span>
                  <span className="font-extrabold text-slate-100">{item.value}%</span>
                </div>
                <div className="h-2.5 w-full bg-slate-950 rounded overflow-hidden">
                  <div
                    style={{
                      width: `${item.value}%`,
                      backgroundColor: item.color,
                    }}
                    className="h-full rounded transition-all duration-500"
                  ></div>
                </div>
              </div>
            ))}
          </div>

          {/* Recharts Pie-like visual using radial BarChart */}
          <div className="h-44 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" barSize={12}>
                <XAxis type="number" hide domain={[0, 100]} />
                <YAxis type="category" dataKey="name" hide />
                <Tooltip
                  cursor={{ fill: 'rgba(255, 255, 255, 0.02)' }}
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="glass-panel p-2 rounded text-[10px] border border-white/10">
                          <span className="font-bold block text-slate-100">{data.name}</span>
                          <span className="text-blue-400 font-extrabold">{data.value}% Impact</span>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                  {chartData.map((entry, index) => (
                    <Bar key={`bar-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Fit Quality Widget */}
        <div className="grid grid-cols-2 gap-4 bg-slate-950/50 p-4 rounded-lg border border-white/5">
          <div>
            <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
              Reinforcement Learning Accuracy
            </span>
            <span className="text-xl font-black text-emerald-400 text-glow-green">
              {(activeWeights.accuracy_on_fit * 100).toFixed(2)}%
            </span>
          </div>
          <div>
            <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-1">
              Sample Signals Backed
            </span>
            <span className="text-xl font-black text-slate-200">
              {activeWeights.signals_used_for_fit} Signals
            </span>
          </div>
        </div>
      </div>

      {/* ─── Column 2: Weight Evolution Center ─── */}
      <div className="glass-panel p-5 rounded-xl border border-white/5 bg-slate-900/40 space-y-4">
        <div className="flex items-center justify-between border-b border-white/5 pb-3">
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
            <History className="h-4.5 w-4.5 text-indigo-400" />
            Weights Evolution & Convergence
          </h3>
          <button
            onClick={loadAnalytics}
            className="text-slate-400 hover:text-white p-1 rounded hover:bg-white/5 transition-colors cursor-pointer"
          >
            <RefreshCw className="h-3.5 w-3.5" />
          </button>
        </div>

        {/* Recharts Area Chart showing weight convergence over time */}
        <div className="h-48 w-full mt-2">
          {historyData.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={historyData} margin={{ left: -20, right: 10, top: 10, bottom: 0 }}>
                <XAxis dataKey="version" tick={{ fill: '#94a3b8', fontSize: 10 }} stroke="rgba(255,255,255,0.05)" />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} stroke="rgba(255,255,255,0.05)" domain={[0, 50]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'rgba(10, 15, 30, 0.95)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '8px',
                    fontSize: '11px',
                  }}
                />
                <Legend iconType="circle" wrapperStyle={{ fontSize: '10px', paddingTop: '10px' }} />
                <Area type="monotone" dataKey="Volume" stackId="1" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.15} />
                <Area type="monotone" dataKey="Momentum" stackId="1" stroke="#6366f1" fill="#6366f1" fillOpacity={0.15} />
                <Area type="monotone" dataKey="Sentiment" stackId="1" stroke="#a855f7" fill="#a855f7" fillOpacity={0.15} />
                <Area type="monotone" dataKey="False Breakout" stackId="1" stroke="#ec4899" fill="#ec4899" fillOpacity={0.15} />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-xs text-slate-500 italic">
              Insufficient history to chart weight evolution.
            </div>
          )}
        </div>

        {/* Explainers */}
        <div className="p-3 bg-slate-950/20 border border-white/5 rounded text-[10px] text-slate-400 leading-normal flex gap-2 items-start">
          <Zap className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
          <p>
            The **Confidence Optimizer** continuously adapts the factor weights by reviewing recorded actual outcomes.
            As outcomes are confirmed, the agent runs a mini-gradient step to align predictions with actual breakout occurrences, optimizing accuracy and weeding out false bull-traps.
          </p>
        </div>
      </div>
    </div>
  );
}
