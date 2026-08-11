import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import type { AnalyticsData } from '../services/api';
import { BarChart3, Clock, HelpCircle, HardDrive, Trash2, CheckCircle, RefreshCw } from 'lucide-react';

export const Analytics: React.FC = () => {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(false);
  const [resetSuccess, setResetSuccess] = useState(false);

  const fetchAnalytics = async () => {
    setLoading(true);
    try {
      const res = await api.getAnalytics();
      setData(res);
    } catch (err: any) {
      console.error('Failed to load metrics:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const handleReset = async () => {
    if (confirm('Are you sure you want to purge all historical usage logs and reset metrics?')) {
      try {
        await api.resetAnalytics();
        setResetSuccess(true);
        fetchAnalytics();
        setTimeout(() => setResetSuccess(false), 3000);
      } catch (err: any) {
        alert(`Reset failed: ${err.message}`);
      }
    }
  };

  // Render a custom SVG Bar Chart showing chunks per document
  const renderChunksBarChart = () => {
    if (!data || data.uploads.length === 0) {
      return (
        <div className="h-full flex items-center justify-center text-xs text-slate-500 italic">
          No document data available.
        </div>
      );
    }

    const items = data.uploads;
    const maxChunks = Math.max(...items.map(item => item.chunk_count), 1);
    
    return (
      <div className="space-y-4">
        <span className="text-xs font-semibold text-slate-400 block uppercase tracking-wider">Chunks per Document</span>
        <div className="space-y-3 max-h-[220px] overflow-y-auto pr-1">
          {items.map((item, idx) => {
            const pct = (item.chunk_count / maxChunks) * 100;
            return (
              <div key={idx} className="space-y-1">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-medium text-slate-300 truncate max-w-[200px]" title={item.filename}>
                    {item.filename}
                  </span>
                  <span className="font-semibold text-indigo-400">{item.chunk_count} chunks</span>
                </div>
                <div className="w-full bg-slate-900 border border-slate-800 rounded-full h-3.5 overflow-hidden p-[2px]">
                  <div
                    className="bg-gradient-to-r from-blue-500 to-indigo-500 h-full rounded-full transition-all duration-500"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  // Render a custom SVG Line Chart showing query latency trends
  const renderLatencyLineChart = () => {
    if (!data || data.queries.length === 0) {
      return (
        <div className="h-full flex items-center justify-center text-xs text-slate-500 italic py-12">
          No query logs available yet.
        </div>
      );
    }

    const items = data.queries.slice(-10); // Show last 10 queries
    const maxLatency = Math.max(...items.map(item => item.latency_seconds), 1);
    
    // SVG chart dimensions
    const width = 500;
    const height = 140;
    const padding = 20;
    
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;
    
    // Map data points to SVG coordinates
    const points = items.map((item, idx) => {
      const x = padding + (idx / Math.max(items.length - 1, 1)) * chartWidth;
      const y = height - padding - (item.latency_seconds / maxLatency) * chartHeight;
      return { x, y, val: item.latency_seconds };
    });
    
    const dPath = points.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
    
    return (
      <div className="space-y-4">
        <span className="text-xs font-semibold text-slate-400 block uppercase tracking-wider">Query Latency Trend (Last 10 Queries)</span>
        <div className="bg-slate-950/60 p-4 border border-slate-900 rounded-xl relative">
          <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
            {/* Grid Lines */}
            <line x1={padding} y1={padding} x2={width-padding} y2={padding} stroke="rgba(255,255,255,0.03)" strokeWidth={1} />
            <line x1={padding} y1={height/2} x2={width-padding} y2={height/2} stroke="rgba(255,255,255,0.03)" strokeWidth={1} />
            <line x1={padding} y1={height-padding} x2={width-padding} y2={height-padding} stroke="rgba(255,255,255,0.08)" strokeWidth={1} />
            
            {/* Line Path */}
            <path d={dPath} fill="none" stroke="url(#lineGradient)" strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" />
            
            {/* Line Gradient */}
            <defs>
              <linearGradient id="lineGradient" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#3b82f6" />
                <stop offset="100%" stopColor="#c084fc" />
              </linearGradient>
            </defs>
            
            {/* Interactive Circles */}
            {points.map((p, idx) => (
              <g key={idx}>
                <circle cx={p.x} cy={p.y} r={4} fill="#818cf8" stroke="#020617" strokeWidth={1.5} className="cursor-pointer" />
                <title>Latency: {p.val.toFixed(2)}s</title>
              </g>
            ))}
          </svg>
          <div className="absolute top-2 right-2 text-[10px] text-slate-500 font-bold bg-slate-900 border border-slate-800 px-2 py-0.5 rounded">
            Max Latency: {maxLatency.toFixed(2)}s
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight font-outfit text-white flex items-center gap-3">
            <BarChart3 className="w-8 h-8 text-indigo-400" />
            System Performance Analytics
          </h1>
          <p className="text-slate-400 mt-2">
            Monitor real-time parsing speeds, vector ingestion loads, Q&A reasoning latencies, and usage statistics.
          </p>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          <button
            onClick={fetchAnalytics}
            disabled={loading}
            className="p-2.5 bg-slate-900 hover:bg-slate-850 border border-slate-800 rounded-xl text-slate-300 hover:text-white transition-all text-xs font-semibold flex items-center gap-1.5"
            title="Refresh metrics data"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          
          <button
            onClick={handleReset}
            className="px-4 py-2.5 bg-slate-900 hover:bg-rose-950/20 border border-slate-800 hover:border-rose-900/30 text-rose-400 hover:text-rose-300 rounded-xl transition-all text-xs font-semibold flex items-center gap-1.5"
          >
            <Trash2 className="w-4 h-4" />
            Clear Logs
          </button>
        </div>
      </div>

      {resetSuccess && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-emerald-300 text-xs font-semibold flex items-center gap-1.5 animate-pulse">
          <CheckCircle className="w-4.5 h-4.5 text-emerald-400" /> Analytics logs cleared successfully.
        </div>
      )}

      {data && (
        <>
          {/* Metrics Panel Grid */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="glass-panel p-5 rounded-2xl flex items-center gap-4">
              <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center border border-indigo-500/20 flex-shrink-0">
                <HardDrive className="w-5 h-5 text-indigo-400" />
              </div>
              <div className="min-w-0">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Total Chunks</span>
                <span className="text-xl font-bold font-outfit text-white block mt-0.5 truncate">
                  {data.system_metrics.total_chunks_indexed}
                </span>
              </div>
            </div>
            
            <div className="glass-panel p-5 rounded-2xl flex items-center gap-4">
              <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center border border-indigo-500/20 flex-shrink-0">
                <HelpCircle className="w-5 h-5 text-indigo-400" />
              </div>
              <div className="min-w-0">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Queries Served</span>
                <span className="text-xl font-bold font-outfit text-white block mt-0.5 truncate">
                  {data.system_metrics.total_queries_served}
                </span>
              </div>
            </div>

            <div className="glass-panel p-5 rounded-2xl flex items-center gap-4">
              <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center border border-indigo-500/20 flex-shrink-0">
                <Clock className="w-5 h-5 text-indigo-400" />
              </div>
              <div className="min-w-0">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Average Query speed</span>
                <span className="text-xl font-bold font-outfit text-white block mt-0.5 truncate">
                  {data.system_metrics.average_query_latency.toFixed(2)}s
                </span>
              </div>
            </div>

            <div className="glass-panel p-5 rounded-2xl flex items-center gap-4">
              <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center border border-indigo-500/20 flex-shrink-0">
                <Clock className="w-5 h-5 text-indigo-400" />
              </div>
              <div className="min-w-0">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Average Ingest latency</span>
                <span className="text-xl font-bold font-outfit text-white block mt-0.5 truncate">
                  {data.system_metrics.average_ingest_latency.toFixed(2)}s
                </span>
              </div>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="glass-panel p-6 rounded-2xl">
              {renderChunksBarChart()}
            </div>
            <div className="glass-panel p-6 rounded-2xl">
              {renderLatencyLineChart()}
            </div>
          </div>

          {/* Historic query Log */}
          <div className="glass-panel p-6 rounded-2xl space-y-4">
            <h2 className="text-md font-bold text-white border-b border-slate-800 pb-3 flex items-center gap-2">
              <Clock className="w-4.5 h-4.5 text-indigo-400" />
              Historical Query Logs (Last 10 Events)
            </h2>

            {data.queries.length === 0 ? (
              <div className="text-center py-8 text-slate-500 text-xs italic">
                No queries logged in the analytics history.
              </div>
            ) : (
              <div className="overflow-x-auto border border-slate-850 rounded-xl">
                <table className="min-w-full divide-y divide-slate-850 text-left text-xs text-slate-300">
                  <thead className="bg-slate-900/60 font-outfit">
                    <tr>
                      <th className="px-4 py-3 font-semibold">Timestamp</th>
                      <th className="px-4 py-3 font-semibold">User Query</th>
                      <th className="px-4 py-3 font-semibold">Citations Cited</th>
                      <th className="px-4 py-3 font-semibold text-right">Latency</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-850 bg-slate-950/20">
                    {data.queries.slice(-10).reverse().map((q, idx) => (
                      <tr key={idx} className="hover:bg-slate-900/30">
                        <td className="px-4 py-3 font-medium text-slate-500 whitespace-nowrap">
                          {new Date(q.timestamp * 1000).toLocaleTimeString()}
                        </td>
                        <td className="px-4 py-3 font-medium break-all max-w-[280px]">
                          "{q.query}"
                        </td>
                        <td className="px-4 py-3 font-semibold text-indigo-400 text-center">
                          {q.citation_count}
                        </td>
                        <td className="px-4 py-3 font-semibold text-right text-emerald-400 whitespace-nowrap">
                          {q.latency_seconds.toFixed(2)}s
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};
