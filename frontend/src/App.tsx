import { useState, useEffect } from 'react';
import { api } from './services/api';
import type { LibraryStats, ConfigDetails } from './services/api';
import { Dashboard } from './pages/Dashboard';
import { Chat } from './pages/Chat';
import { Summarizer } from './pages/Summarizer';
import { Comparison } from './pages/Comparison';
import { ResearchGaps } from './pages/ResearchGaps';
import { Analytics } from './pages/Analytics';
import { Settings } from './pages/Settings';
import { BookOpen, MessageSquare, FileText, Columns, Lightbulb, BarChart3, Settings as SettingsIcon, ChevronLeft, ChevronRight, Cpu } from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState<string>('Dashboard');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [library, setLibrary] = useState<LibraryStats | null>(null);
  const [config, setConfig] = useState<ConfigDetails | null>(null);
  const [selectedFiles, setSelectedFiles] = useState<string[]>([]);

  const fetchLibrary = async () => {
    try {
      const stats = await api.getLibrary();
      setLibrary(stats);
    } catch (err) {
      console.error('Failed to load library:', err);
    }
  };

  const fetchConfig = async () => {
    try {
      const details = await api.getConfig();
      setConfig(details);
    } catch (err) {
      console.error('Failed to load config details:', err);
    }
  };

  useEffect(() => {
    fetchLibrary();
    fetchConfig();
  }, []);

  const handleSelectFile = (filename: string) => {
    setSelectedFiles((prev) =>
      prev.includes(filename) ? prev.filter((f) => f !== filename) : [...prev, filename]
    );
  };

  const handleSelectAllFiles = (filenames: string[]) => {
    setSelectedFiles(filenames);
  };

  // Nav Items list
  const navItems = [
    { name: 'Dashboard', icon: BookOpen },
    { name: 'Research Chat', icon: MessageSquare },
    { name: 'Summarizer', icon: FileText },
    { name: 'Comparison', icon: Columns },
    { name: 'Research Gaps', icon: Lightbulb },
    { name: 'Analytics', icon: BarChart3 },
    { name: 'Settings', icon: SettingsIcon },
  ];

  // Render view router
  const renderContent = () => {
    switch (activeTab) {
      case 'Dashboard':
        return (
          <Dashboard
            library={library}
            onRefreshLibrary={fetchLibrary}
            selectedFiles={selectedFiles}
            onSelectFile={handleSelectFile}
            onSelectAllFiles={handleSelectAllFiles}
          />
        );
      case 'Research Chat':
        return <Chat library={library} />;
      case 'Summarizer':
        return <Summarizer library={library} />;
      case 'Comparison':
        return <Comparison library={library} selectedFiles={selectedFiles} />;
      case 'Research Gaps':
        return <ResearchGaps library={library} selectedFiles={selectedFiles} />;
      case 'Analytics':
        return <Analytics />;
      case 'Settings':
        return <Settings onConfigChange={fetchConfig} config={config} />;
      default:
        return <Dashboard library={library} onRefreshLibrary={fetchLibrary} selectedFiles={selectedFiles} onSelectFile={handleSelectFile} onSelectAllFiles={handleSelectAllFiles} />;
    }
  };

  // Active Engine badge color & label
  const renderEngineBadge = () => {
    if (!config) return null;
    const isMock = config.use_mock_ai;
    return (
      <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-full border bg-slate-900/60 backdrop-blur-md text-xs font-semibold select-none border-slate-800">
        <span
          className={`h-2 w-2 rounded-full ${isMock ? 'bg-rose-500 animate-pulse' : 'bg-emerald-500'}`}
        />
        <span className="text-slate-400 font-medium">Engine:</span>
        <span className={isMock ? 'text-rose-400' : 'text-emerald-400'}>
          {isMock ? 'Mock AI' : `Gemini (${config.ai_model})`}
        </span>
      </div>
    );
  };

  return (
    <div className="min-h-screen flex text-slate-100 bg-slate-950 font-sans">
      {/* Sidebar navigation */}
      <aside
        className={`bg-slate-900/95 border-r border-slate-800/60 flex flex-col justify-between p-4 z-40 transition-all duration-300 ${
          sidebarCollapsed ? 'w-20' : 'w-72'
        }`}
      >
        <div className="space-y-6">
          {/* Logo / Sidebar Header */}
          <div className="flex items-center justify-between border-b border-slate-800/80 pb-4">
            {!sidebarCollapsed && (
              <div className="flex items-center gap-2">
                <span className="text-2xl">🔬</span>
                <div>
                  <h1 className="text-md font-bold tracking-wider font-outfit text-white leading-none">
                    ResearchLens AI
                  </h1>
                  <span className="text-[10px] text-slate-400 font-semibold uppercase tracking-wider block mt-1">
                    Academic Assistant
                  </span>
                </div>
              </div>
            )}
            {sidebarCollapsed && (
              <span className="text-2xl block mx-auto py-1" title="ResearchLens AI">🔬</span>
            )}
            
            <button
              onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
              className="p-1.5 rounded-lg bg-slate-950 hover:bg-slate-800 border border-slate-800/60 text-slate-400 hover:text-white transition-all flex items-center justify-center mx-auto"
            >
              {sidebarCollapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
            </button>
          </div>

          {/* Navigation Links */}
          <nav className="space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.name;
              return (
                <button
                  key={item.name}
                  onClick={() => setActiveTab(item.name)}
                  className={`w-full flex items-center gap-3.5 px-4 py-3 rounded-xl transition-all duration-200 ${
                    isActive
                      ? 'bg-gradient-to-r from-blue-600/20 to-indigo-600/20 border border-indigo-500/35 text-indigo-300 font-semibold shadow-md shadow-indigo-950/20'
                      : 'border border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
                  }`}
                  title={sidebarCollapsed ? item.name : undefined}
                >
                  <Icon className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-indigo-400' : ''}`} />
                  {!sidebarCollapsed && <span className="text-sm font-medium font-outfit">{item.name}</span>}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Sidebar Footer */}
        {!sidebarCollapsed && (
          <div className="border-t border-slate-800/60 pt-4 text-center">
            <span className="text-[10px] text-slate-500 font-medium block">
              ResearchLens AI v2.0.0
            </span>
            <span className="text-[9px] text-slate-600 mt-0.5 block leading-normal">
              Modular RAG Engine
            </span>
          </div>
        )}
      </aside>

      {/* Main viewport */}
      <main className="flex-1 flex flex-col min-w-0 h-screen overflow-hidden">
        {/* Top Navbar */}
        <header className="h-16 border-b border-slate-800/40 bg-slate-950/60 backdrop-blur-md flex items-center justify-between px-8 z-30 flex-shrink-0">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4 text-indigo-400" />
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider font-outfit">
              Active Workspace
            </span>
          </div>
          
          <div className="flex items-center gap-4">
            {selectedFiles.length > 0 && (
              <span className="text-xs text-indigo-400 font-semibold bg-indigo-600/10 px-3 py-1 rounded-full border border-indigo-500/20">
                {selectedFiles.length} Paper{selectedFiles.length > 1 ? 's' : ''} Selected
              </span>
            )}
            {renderEngineBadge()}
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 overflow-y-auto p-8 min-h-0 bg-transparent">
          <div className="max-w-7xl mx-auto h-full">
            {renderContent()}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
