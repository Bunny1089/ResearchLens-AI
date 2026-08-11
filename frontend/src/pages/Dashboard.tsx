import React, { useState, useRef } from 'react';
import { api } from '../services/api';
import type { LibraryStats } from '../services/api';
import { Upload, FileText, Trash2, Cpu, Check, AlertCircle, FilePlus2, BookOpen } from 'lucide-react';

interface DashboardProps {
  library: LibraryStats | null;
  onRefreshLibrary: () => void;
  selectedFiles: string[];
  onSelectFile: (filename: string) => void;
  onSelectAllFiles: (filenames: string[]) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  library,
  onRefreshLibrary,
  selectedFiles,
  onSelectFile,
  onSelectAllFiles,
}) => {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadStep, setUploadStep] = useState<string>(''); // 'Uploading', 'Parsing', 'Embedding', 'Indexing', 'Completed'
  const [errorMsg, setErrorMsg] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const processFile = async (file: File) => {
    setUploading(true);
    setErrorMsg('');
    
    // Animate through ingestion steps during processing
    const steps = ['Parsing PDF contents...', 'Chunking text into passages...', 'Generating local embeddings...', 'Indexing vector database...'];
    let stepIdx = 0;
    setUploadStep(steps[0]);
    const stepInterval = setInterval(() => {
      if (stepIdx < steps.length - 1) {
        stepIdx++;
        setUploadStep(steps[stepIdx]);
      }
    }, 1200);

    try {
      await api.uploadFile(file);
      clearInterval(stepInterval);
      setUploadStep('Vector index updated!');
      setTimeout(() => {
        setUploading(false);
        onRefreshLibrary();
      }, 1000);
    } catch (err: any) {
      clearInterval(stepInterval);
      setErrorMsg(err.message || 'Failed to process document.');
      setUploading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      processFile(file);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      processFile(e.target.files[0]);
    }
  };

  const handleDelete = async (filename: string) => {
    if (confirm(`Are you sure you want to remove '${filename}' from the library?`)) {
      try {
        await api.deleteFile(filename);
        onRefreshLibrary();
      } catch (err: any) {
        alert(`Deletion failed: ${err.message}`);
      }
    }
  };

  const handleSelectAll = () => {
    if (!library) return;
    const allNames = library.file_details.map(f => f.filename);
    if (selectedFiles.length === allNames.length) {
      onSelectAllFiles([]); // Uncheck all
    } else {
      onSelectAllFiles(allNames); // Check all
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight font-outfit text-white flex items-center gap-3">
          <BookOpen className="w-8 h-8 text-indigo-400" />
          Dashboard & Document Library
        </h1>
        <p className="text-slate-400 mt-2">
          Ingest new research paper PDFs locally, clean text structure, and index them into ChromaDB collection storage.
        </p>
      </div>

      {/* KPI Cards */}
      {library && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="glass-panel p-6 rounded-2xl bg-gradient-to-br from-indigo-900/10 to-slate-900/40 border border-slate-800/80 hover:border-indigo-500/25 transition-all">
            <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider font-outfit">Papers Indexed</h3>
            <p className="text-3xl font-bold font-outfit bg-gradient-to-r from-indigo-400 to-purple-400 -webkit-background-clip: text -webkit-text-fill-color: transparent text-white mt-2">
              {library.total_files}
            </p>
          </div>
          <div className="glass-panel p-6 rounded-2xl bg-gradient-to-br from-indigo-900/10 to-slate-900/40 border border-slate-800/80 hover:border-indigo-500/25 transition-all">
            <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider font-outfit">Vector Chunks Generated</h3>
            <p className="text-3xl font-bold font-outfit bg-gradient-to-r from-cyan-400 to-blue-400 -webkit-background-clip: text -webkit-text-fill-color: transparent text-white mt-2">
              {library.total_chunks}
            </p>
          </div>
          <div className="glass-panel p-6 rounded-2xl bg-gradient-to-br from-indigo-900/10 to-slate-900/40 border border-slate-800/80 hover:border-indigo-500/25 transition-all flex items-center gap-4">
            <div className="w-10 h-10 bg-indigo-500/10 rounded-xl flex items-center justify-center border border-indigo-500/20">
              <Cpu className="w-5 h-5 text-indigo-400" />
            </div>
            <div>
              <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider font-outfit">Embedding model</h3>
              <p className="text-sm font-semibold text-white mt-1">
                BAAI/bge-small-en-v1.5
              </p>
              <span className="text-[10px] text-emerald-400 font-medium block">Local CPU execution (100% Offline)</span>
            </div>
          </div>
        </div>
      )}

      {/* Upload Zone & Document Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Container */}
        <div className="glass-panel p-6 rounded-2xl lg:col-span-1 space-y-6">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <FilePlus2 className="w-5 h-5 text-indigo-400" />
            Ingest New Literature
          </h2>

          <div
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all flex flex-col items-center justify-center min-h-[220px] ${
              dragActive
                ? 'border-indigo-500 bg-indigo-500/5'
                : 'border-slate-800 hover:border-slate-700 bg-slate-950/40'
            }`}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              accept=".pdf"
              className="hidden"
            />
            {uploading ? (
              <div className="space-y-4">
                <div className="w-12 h-12 rounded-full border-2 border-indigo-500/20 border-t-indigo-500 animate-spin mx-auto" />
                <div>
                  <span className="text-sm font-semibold text-white block">{uploadStep}</span>
                  <span className="text-xs text-slate-400 mt-1 block">Vectorizing chunks locally...</span>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="w-12 h-12 bg-slate-900 border border-slate-800 rounded-2xl flex items-center justify-center mx-auto shadow-md">
                  <Upload className="w-6 h-6 text-slate-400" />
                </div>
                <div>
                  <span className="text-sm font-semibold text-white block">Drag & Drop PDF here</span>
                  <span className="text-xs text-slate-400 mt-1 block">or click to browse local files</span>
                </div>
                <span className="text-[10px] text-slate-500 block">Maximum PDF size: 50MB</span>
              </div>
            )}
          </div>

          {errorMsg && (
            <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-xl flex gap-3 text-rose-300 text-sm leading-relaxed">
              <AlertCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
              <div>
                <span className="font-semibold block">Ingestion Failed</span>
                <span className="text-xs opacity-90 mt-1 block">{errorMsg}</span>
              </div>
            </div>
          )}
        </div>

        {/* Library list */}
        <div className="glass-panel p-6 rounded-2xl lg:col-span-2 space-y-6">
          <div className="flex justify-between items-center border-b border-slate-800 pb-3">
            <h2 className="text-lg font-semibold text-white flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-indigo-400" />
              Active Collections
            </h2>
            {library && library.file_details.length > 0 && (
              <button
                onClick={handleSelectAll}
                className="text-xs text-indigo-400 hover:text-indigo-300 transition-colors font-medium"
              >
                {selectedFiles.length === library.file_details.length ? 'Deselect All' : 'Select All'}
              </button>
            )}
          </div>

          {!library || library.file_details.length === 0 ? (
            <div className="text-center py-12 space-y-3">
              <FileText className="w-12 h-12 text-slate-600 mx-auto" />
              <p className="text-slate-400 text-sm font-medium">No documents in active library collections.</p>
              <p className="text-xs text-slate-500">Drag and drop a PDF on the left panel to begin your project.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-h-[360px] overflow-y-auto pr-1">
              {library.file_details.map((file) => {
                const isSelected = selectedFiles.includes(file.filename);
                return (
                  <div
                    key={file.filename}
                    onClick={() => onSelectFile(file.filename)}
                    className={`p-4 rounded-xl border transition-all cursor-pointer flex justify-between items-start ${
                      isSelected
                        ? 'bg-indigo-600/10 border-indigo-500/40 shadow-md shadow-indigo-900/10'
                        : 'bg-slate-900/30 border-slate-800/80 hover:border-slate-700/80'
                    }`}
                  >
                    <div className="flex gap-3">
                      <div
                        className={`w-5 h-5 rounded border mt-0.5 flex items-center justify-center transition-colors ${
                          isSelected
                            ? 'bg-indigo-600 border-indigo-500 text-white'
                            : 'border-slate-700 bg-slate-950'
                        }`}
                      >
                        {isSelected && <Check className="w-3.5 h-3.5" />}
                      </div>
                      <div className="space-y-1 pr-4">
                        <span className="text-sm font-semibold text-white line-clamp-1 break-all" title={file.filename}>
                          {file.filename}
                        </span>
                        <span className="text-xs text-slate-400 font-medium block">
                          Pages: {file.pages}
                        </span>
                      </div>
                    </div>
                    
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(file.filename);
                      }}
                      className="text-slate-400 hover:text-rose-400 p-1.5 rounded-lg hover:bg-slate-900/80 transition-all flex-shrink-0"
                      title="Remove document from vector store"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
