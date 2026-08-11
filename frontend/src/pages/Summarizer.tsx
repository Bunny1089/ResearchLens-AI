import React, { useState } from 'react';
import { api } from '../services/api';
import type { LibraryStats } from '../services/api';
import { FileText, Sparkles, FileDown, AlertCircle } from 'lucide-react';
import { Markdown } from '../components/Markdown';

interface SummarizerProps {
  library: LibraryStats | null;
}

export const Summarizer: React.FC<SummarizerProps> = ({ library }) => {
  const [selectedFile, setSelectedFile] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const handleSummarize = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setErrorMsg('');
    setSummary('');

    try {
      const res = await api.summarize(selectedFile);
      setSummary(res.summary);
    } catch (err: any) {
      setErrorMsg(err.message || 'Summarization pipeline failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!summary) return;
    const blob = new Blob([summary], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${selectedFile.replace('.pdf', '')}_summary.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight font-outfit text-white flex items-center gap-3">
          <FileText className="w-8 h-8 text-indigo-400" />
          Structured Document Summarizer
        </h1>
        <p className="text-slate-400 mt-2">
          Generate comprehensive peer-review summaries containing Objectives, Methodology, Findings, and Limitations.
        </p>
      </div>

      {!library || library.total_files === 0 ? (
        <div className="glass-panel p-8 rounded-2xl text-center py-16 space-y-4">
          <FileText className="w-16 h-16 text-slate-700 mx-auto" />
          <h2 className="text-lg font-semibold text-white">No Indexed Papers Found</h2>
          <p className="text-slate-400 text-sm max-w-md mx-auto leading-relaxed">
            Please go to the **Dashboard** and upload research papers first to enable summary generation features.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Action Control Panel */}
          <div className="glass-panel p-6 rounded-2xl lg:col-span-1 space-y-6 self-start">
            <h2 className="text-md font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              Summarization Controls
            </h2>

            <div className="space-y-4">
              <div className="space-y-2">
                <label className="text-xs font-semibold text-slate-400 block">Select Paper to Analyze</label>
                <select
                  value={selectedFile}
                  onChange={(e) => setSelectedFile(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-xs text-slate-200 focus:outline-none focus:border-indigo-500 transition-all font-medium font-outfit"
                >
                  <option value="">-- Choose a Paper --</option>
                  {library.files_list.map((file) => (
                    <option key={file} value={file}>
                      {file}
                    </option>
                  ))}
                </select>
              </div>

              <button
                type="button"
                onClick={handleSummarize}
                disabled={loading || !selectedFile}
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:from-indigo-900 disabled:to-slate-950 text-white font-medium py-3 rounded-xl shadow-lg shadow-indigo-950/20 hover:shadow-indigo-500/10 transition-all text-xs flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border border-white/20 border-t-white rounded-full animate-spin" />
                    Reading Literature...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    Generate Summary
                  </>
                )}
              </button>

              {summary && (
                <button
                  type="button"
                  onClick={handleDownload}
                  className="w-full bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-xl py-3 text-slate-200 hover:text-white transition-all text-xs font-medium flex items-center justify-center gap-2"
                >
                  <FileDown className="w-4 h-4" />
                  Export Summary (.md)
                </button>
              )}
            </div>

            {errorMsg && (
              <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-xl flex gap-3 text-rose-300 text-xs leading-normal">
                <AlertCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
                <div>
                  <span className="font-semibold block">Generation Failed</span>
                  <span className="opacity-90 mt-0.5 block">{errorMsg}</span>
                </div>
              </div>
            )}
          </div>

          {/* Summary Output Board */}
          <div className="glass-panel p-6 rounded-2xl lg:col-span-3 min-h-[400px] flex flex-col">
            <h2 className="text-md font-bold text-white border-b border-slate-800 pb-3">
              Review Report Workspace
            </h2>
            
            <div className="flex-1 mt-4">
              {loading ? (
                <div className="h-full flex flex-col justify-center items-center text-center space-y-3 py-16">
                  <div className="w-10 h-10 border-2 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin" />
                  <span className="text-xs text-slate-400 font-semibold animate-pulse">
                    Synthesizing PDF chunks into a peer-review report...
                  </span>
                </div>
              ) : summary ? (
                <div className="prose prose-invert max-w-none text-slate-200">
                  <Markdown content={summary} />
                </div>
              ) : (
                <div className="h-full flex flex-col justify-center items-center text-center py-20 space-y-3">
                  <FileText className="w-12 h-12 text-slate-700" />
                  <p className="text-xs text-slate-500 max-w-xs leading-relaxed">
                    Select a research document from the control panel and generate its structured summary report.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
