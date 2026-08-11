import React, { useState } from 'react';
import { api } from '../services/api';
import type { Citation, LibraryStats } from '../services/api';
import { MessageSquare, Send, Sparkles, Filter, HelpCircle } from 'lucide-react';
import { Markdown } from '../components/Markdown';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  duration?: number;
}

interface ChatProps {
  library: LibraryStats | null;
}

export const Chat: React.FC<ChatProps> = ({ library }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [scopeFile, setScopeFile] = useState<string>('All Documents');
  const [loading, setLoading] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);

  const suggestions = [
    'What is the main methodology used?',
    'What are the major results and contributions?',
    'Detail the limitations and future scope.',
    'Compare the datasets or experimental setups.',
  ];

  const handleSend = async (text: string) => {
    if (!text.trim() || loading) return;
    
    const userMessage: Message = { role: 'user', content: text };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    
    try {
      const filter = scopeFile === 'All Documents' ? undefined : scopeFile;
      const res = await api.chat(text, filter);
      
      const assistantMessage: Message = {
        role: 'assistant',
        content: res.answer,
        citations: res.citations,
        duration: res.duration_seconds,
      };
      
      setMessages(prev => [...prev, assistantMessage]);
    } catch (err: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `⚠️ Error executing query: ${err.message || 'Server timeout.'}`,
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestionClick = (sug: string) => {
    handleSend(sug);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-140px)] space-y-4">
      {/* Header and Scope Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight font-outfit text-white flex items-center gap-3">
            <MessageSquare className="w-8 h-8 text-indigo-400" />
            Research Q&A Assistant
          </h1>
          <p className="text-slate-400 mt-1">
            Query your indexed academic collection. Inline citations resolve dynamically to reveal excerpts.
          </p>
        </div>

        {/* Dropdown Scope Selector */}
        {library && library.files_list.length > 0 && (
          <div className="relative flex-shrink-0 flex items-center gap-2">
            <span className="text-xs text-slate-400 font-medium flex items-center gap-1">
              <Filter className="w-3.5 h-3.5" /> Scope:
            </span>
            <select
              value={scopeFile}
              onChange={(e) => setScopeFile(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500 transition-all font-medium font-outfit"
            >
              <option value="All Documents">All Documents ({library.total_files})</option>
              {library.files_list.map((file) => (
                <option key={file} value={file}>
                  {file}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {library && library.total_files === 0 ? (
        <div className="glass-panel p-8 rounded-2xl text-center flex-1 flex flex-col items-center justify-center space-y-4">
          <MessageSquare className="w-16 h-16 text-slate-700" />
          <h2 className="text-lg font-semibold text-white">No Indexed Papers Found</h2>
          <p className="text-slate-400 text-sm max-w-md mx-auto leading-relaxed">
            Your vector database collection is currently empty. Please go to the **Dashboard** and upload research papers to begin querying context.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 flex-1 min-h-0">
          {/* Main Chat Workspace */}
          <div className="glass-panel rounded-2xl p-6 lg:col-span-3 flex flex-col h-full min-h-0">
            {/* Scrollable messages container */}
            <div className="flex-1 overflow-y-auto space-y-6 mb-4 pr-1">
              {messages.length === 0 ? (
                <div className="h-full flex flex-col justify-center items-center text-center space-y-6 px-4">
                  <div className="w-16 h-16 bg-slate-900 border border-slate-800 rounded-3xl flex items-center justify-center shadow-lg shadow-slate-950/40">
                    <Sparkles className="w-8 h-8 text-indigo-400 animate-pulse-subtle" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white font-outfit">How can I assist your review?</h3>
                    <p className="text-slate-400 text-sm max-w-sm mt-2 leading-relaxed">
                      Select a quick suggestion chip or write a custom question below to retrieve annotated answers.
                    </p>
                  </div>

                  {/* Suggestion Chips */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl w-full">
                    {suggestions.map((sug, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSuggestionClick(sug)}
                        className="text-left p-3.5 rounded-xl border border-slate-800 bg-slate-950/20 hover:bg-indigo-600/5 hover:border-indigo-500/20 text-xs font-medium text-slate-300 hover:text-white transition-all duration-200 leading-normal"
                      >
                        {sug}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="space-y-6">
                  {messages.map((msg, idx) => (
                    <div
                      key={idx}
                      className={`p-5 rounded-2xl border transition-all ${
                        msg.role === 'user'
                          ? 'bg-slate-900/30 border-slate-800/80'
                          : 'bg-indigo-600/5 border-indigo-500/10'
                      }`}
                    >
                      <div className="flex items-center justify-between border-b border-slate-800/40 pb-2 mb-3">
                        <span
                          className={`text-[10px] font-bold uppercase tracking-wider ${
                            msg.role === 'user' ? 'text-indigo-400' : 'text-purple-400'
                          }`}
                        >
                          {msg.role === 'user' ? 'Researcher' : 'ResearchLens AI'}
                        </span>
                        {msg.duration !== undefined && (
                          <span className="text-[10px] text-slate-500 font-medium">
                            Latency: {msg.duration.toFixed(2)}s
                          </span>
                        )}
                      </div>
                      
                      <div className="text-slate-200 text-sm leading-relaxed whitespace-pre-wrap">
                        {msg.role === 'user' ? (
                          msg.content
                        ) : (
                          <Markdown content={msg.content} />
                        )}
                      </div>

                      {/* Cited Sources section */}
                      {msg.citations && msg.citations.length > 0 && (
                        <div className="mt-5 pt-4 border-t border-slate-800/60">
                          <span className="text-xs text-slate-400 font-semibold block mb-2">
                            Cited Passages:
                          </span>
                          <div className="flex flex-wrap gap-2">
                            {msg.citations.map((cit, cIdx) => (
                              <button
                                key={cIdx}
                                onClick={() => setSelectedCitation(cit)}
                                className="px-3 py-1.5 rounded-lg border border-slate-800/60 bg-slate-950/40 hover:bg-indigo-600/10 hover:border-indigo-500/20 text-xs font-semibold text-slate-300 hover:text-white transition-all flex items-center gap-1.5"
                              >
                                <HelpCircle className="w-3.5 h-3.5 text-indigo-400" />
                                {cit.source} (p. {cit.page})
                              </button>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                  
                  {loading && (
                    <div className="p-5 rounded-2xl border bg-indigo-600/5 border-indigo-500/10 flex items-center gap-3">
                      <div className="w-6 h-6 border-2 border-indigo-500/25 border-t-indigo-500 rounded-full animate-spin" />
                      <span className="text-xs text-slate-400 font-semibold animate-pulse">
                        Synthesizing response and citations...
                      </span>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Input Form */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSend(input);
              }}
              className="flex gap-2 items-center"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask a question about the literature..."
                disabled={loading}
                className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-all font-outfit"
              />
              <button
                type="submit"
                disabled={loading || !input.trim()}
                className="p-3 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:from-indigo-900 disabled:to-slate-950 text-white rounded-xl shadow-lg shadow-indigo-950/30 hover:shadow-indigo-500/20 disabled:shadow-none hover:scale-105 disabled:scale-100 transition-all"
              >
                <Send className="w-5 h-5" />
              </button>
            </form>
          </div>

          {/* Citation Sidebar Panel */}
          <div className="glass-panel rounded-2xl p-6 lg:col-span-1 flex flex-col h-full min-h-0">
            <h2 className="text-md font-bold text-white border-b border-slate-800 pb-3 flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              Citation Inspector
            </h2>

            <div className="flex-1 overflow-y-auto mt-4 space-y-4">
              {selectedCitation ? (
                <div className="space-y-4 animate-fadeIn">
                  <div className="space-y-1">
                    <span className="text-xs font-semibold text-slate-400 block">SOURCE FILE</span>
                    <span className="text-sm font-bold text-white block break-all leading-normal">
                      {selectedCitation.source}
                    </span>
                  </div>
                  <div className="space-y-1">
                    <span className="text-xs font-semibold text-slate-400 block">PAGE</span>
                    <span className="text-sm font-bold text-indigo-400 block font-outfit">
                      Page {selectedCitation.page}
                    </span>
                  </div>
                  <div className="space-y-1">
                    <span className="text-xs font-semibold text-slate-400 block">EXTRACTED EXCERPT</span>
                    <div className="p-4 bg-slate-950 border border-slate-800/80 rounded-xl text-xs text-slate-300 italic leading-relaxed whitespace-pre-wrap">
                      "{selectedCitation.excerpt}"
                    </div>
                  </div>
                  <button
                    onClick={() => setSelectedCitation(null)}
                    className="w-full text-center text-xs text-slate-400 hover:text-white border border-slate-850 hover:border-slate-700 py-2 rounded-xl transition-all"
                  >
                    Clear Inspector
                  </button>
                </div>
              ) : (
                <div className="h-full flex flex-col justify-center items-center text-center p-4 space-y-3">
                  <HelpCircle className="w-8 h-8 text-slate-700" />
                  <p className="text-xs text-slate-500 leading-relaxed">
                    Click any cited passage badge inside answers to inspect the source document excerpts in detail.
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
