import React, { useState } from 'react';
import { api } from '../services/api';
import type { LibraryStats } from '../services/api';
import { Lightbulb, Sparkles, FileDown, AlertCircle } from 'lucide-react';
import { Markdown } from '../components/Markdown';

interface ResearchGapsProps {
  library: LibraryStats | null;
  selectedFiles: string[];
}

export const ResearchGaps: React.FC<ResearchGapsProps> = ({ library, selectedFiles }) => {
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  const handleSynthesize = async () => {
    setLoading(true);
    setErrorMsg('');
    setReport('');

    try {
      // If no files are selected check in global state, default to all indexed files
      const targetFiles = selectedFiles.length > 0 ? selectedFiles : (library?.files_list || []);
      const res = await api.getGaps(targetFiles);
      setReport(res.report);
    } catch (err: any) {
      setErrorMsg(err.message || 'Gap analysis synthesis failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!report) return;
    const blob = new Blob([report], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `research_gaps_report.md`;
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
          <Lightbulb className="w-8 h-8 text-indigo-400" />
          Research Gap Identification
        </h1>
        <p className="text-slate-400 mt-2">
          Synthesize limitations and open challenges across papers to draft new research proposals and questions.
        </p>
      </div>

      {!library || library.total_files === 0 ? (
        <div className="glass-panel p-8 rounded-2xl text-center py-16 space-y-4">
          <Lightbulb className="w-16 h-16 text-slate-700 mx-auto" />
          <h2 className="text-lg font-semibold text-white">No Indexed Papers Found</h2>
          <p className="text-slate-400 text-sm max-w-md mx-auto leading-relaxed">
            Please go to the **Dashboard** and upload research papers first to enable synthesis tools.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Action Control Panel */}
          <div className="glass-panel p-6 rounded-2xl lg:col-span-1 space-y-6 self-start">
            <h2 className="text-md font-bold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              Synthesis Controls
            </h2>

            <div className="space-y-4">
              <div className="space-y-2">
                <span className="text-xs font-semibold text-slate-400 block">Scope of Synthesis</span>
                <p className="text-xs text-slate-400 leading-normal">
                  {selectedFiles.length > 0
                    ? `Running gap identification on the ${selectedFiles.length} selected files.`
                    : `No files selected on Dashboard. Defaulting to all ${library.total_files} files currently indexed.`}
                </p>
                {selectedFiles.length > 0 && (
                  <div className="p-3 bg-slate-950 border border-slate-850 rounded-xl space-y-1.5 max-h-[140px] overflow-y-auto">
                    {selectedFiles.map(f => (
                      <span key={f} className="text-[11px] text-slate-300 font-medium block truncate">
                        • {f}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <button
                type="button"
                onClick={handleSynthesize}
                disabled={loading}
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:from-indigo-900 disabled:to-slate-950 text-white font-medium py-3 rounded-xl shadow-lg shadow-indigo-950/20 hover:shadow-indigo-500/10 transition-all text-xs flex items-center justify-center gap-2"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border border-white/20 border-t-white rounded-full animate-spin" />
                    Extracting Gaps...
                  </>
                ) : (
                  <>
                    <Lightbulb className="w-4 h-4" />
                    Synthesize Gaps
                  </>
                )}
              </button>

              {report && (
                <button
                  type="button"
                  onClick={handleDownload}
                  className="w-full bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-xl py-3 text-slate-200 hover:text-white transition-all text-xs font-medium flex items-center justify-center gap-2"
                >
                  <FileDown className="w-4 h-4" />
                  Export Gaps (.md)
                </button>
              )}
            </div>

            {errorMsg && (
              <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-xl flex gap-3 text-rose-300 text-xs leading-normal">
                <AlertCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
                <div>
                  <span className="font-semibold block">Synthesis Failed</span>
                  <span className="opacity-90 mt-0.5 block">{errorMsg}</span>
                </div>
              </div>
            )}
          </div>

          {/* Output Board */}
          <div className="glass-panel p-6 rounded-2xl lg:col-span-3 min-h-[400px] flex flex-col">
            <h2 className="text-md font-bold text-white border-b border-slate-800 pb-3">
              Research Gap Synthesis Workspace
            </h2>

            <div className="flex-1 mt-4">
              {loading ? (
                <div className="h-full flex flex-col justify-center items-center text-center space-y-3 py-16">
                  <div className="w-10 h-10 border-2 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin" />
                  <span className="text-xs text-slate-400 font-semibold animate-pulse">
                    Synthesizing limitations and formulating future research questions...
                  </span>
                </div>
              ) : report ? (
                <div className="prose prose-invert max-w-none text-slate-200">
                  <Markdown content={report} />
                </div>
              ) : (
                <div className="h-full flex flex-col justify-center items-center text-center py-20 space-y-3">
                  <Lightbulb className="w-12 h-12 text-slate-700" />
                  <p className="text-xs text-slate-500 max-w-xs leading-relaxed">
                    Initiate a comprehensive synthesis across active papers to discover open directions.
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
