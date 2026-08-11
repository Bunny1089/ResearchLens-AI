import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import type { ConfigDetails } from '../services/api';
import { Settings as SettingsIcon, Shield, Cpu, RefreshCw, CheckCircle, XCircle } from 'lucide-react';

interface SettingsProps {
  onConfigChange: () => void;
  config: ConfigDetails | null;
}

export const Settings: React.FC<SettingsProps> = ({ onConfigChange, config }) => {
  const [apiKey, setApiKey] = useState('');
  const [aiModel, setAiModel] = useState('gemini-2.0-flash');
  const [useMockAi, setUseMockAi] = useState(true);
  const [testing, setTesting] = useState(false);
  const [testResult, setTestResult] = useState<{ status: 'success' | 'error' | null; message: string }>({
    status: null,
    message: '',
  });
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (config) {
      setAiModel(config.ai_model);
      setUseMockAi(config.use_mock_ai);
      if (config.api_key_configured) {
        setApiKey('********************************'); // placeholder to display
      } else {
        setApiKey('');
      }
    }
  }, [config]);

  const handleTestConnection = async () => {
    setTesting(true);
    setTestResult({ status: null, message: '' });
    try {
      // If user typed masked characters, test using current backend key
      const keyToTest = apiKey === '********************************' ? '' : apiKey;
      const res = await api.testConfig(keyToTest, aiModel);
      setTestResult({
        status: res.status as 'success' | 'error',
        message: res.message,
      });
    } catch (err: any) {
      setTestResult({ status: 'error', message: err.message || 'Connection test failed.' });
    } finally {
      setTesting(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaveSuccess(false);
    try {
      const keyToSave = apiKey === '********************************' ? '' : apiKey;
      await api.updateConfig({
        api_key: keyToSave,
        ai_model: aiModel,
        use_mock_ai: useMockAi,
      });
      setSaveSuccess(true);
      onConfigChange();
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err: any) {
      alert(`Save failed: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight font-outfit text-white flex items-center gap-3">
          <SettingsIcon className="w-8 h-8 text-indigo-400" />
          Settings & Configurations
        </h1>
        <p className="text-slate-400 mt-2">
          Manage your AI orchestration parameters, Gemini API credentials, and local model behaviors.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Settings Card */}
        <form onSubmit={handleSave} className="glass-panel p-6 rounded-2xl lg:col-span-2 space-y-6">
          <h2 className="text-xl font-semibold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <Cpu className="w-5 h-5 text-indigo-400" />
            Active Engine Profile
          </h2>

          <div className="space-y-4">
            {/* Toggle Mock AI */}
            <div className="flex items-center justify-between p-4 bg-slate-900/40 rounded-xl border border-slate-800/60">
              <div>
                <label className="font-semibold text-white block">Offline Mock Generation Mode</label>
                <span className="text-xs text-slate-400">
                  Simulates LLM summaries and query responses using retrieved local text chunks without calling the Gemini API. Useful for testing or when offline.
                </span>
              </div>
              <button
                type="button"
                onClick={() => setUseMockAi(!useMockAi)}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-200 ${
                  useMockAi ? 'bg-indigo-600' : 'bg-slate-700'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform duration-200 ${
                    useMockAi ? 'translate-x-6' : 'translate-x-1'
                  }`}
                />
              </button>
            </div>

            {/* Model Selector */}
            <div className="space-y-2">
              <label className="text-sm font-semibold text-slate-300 block">Google Gemini Model</label>
              <select
                value={aiModel}
                onChange={(e) => setAiModel(e.target.value)}
                className="w-full bg-slate-900/60 border border-slate-800 rounded-xl px-4 py-3 text-slate-200 focus:outline-none focus:border-indigo-500 transition-all font-outfit"
              >
                <option value="gemini-2.0-flash">Gemini 2.0 Flash (Recommended - Ultra Fast)</option>
                <option value="gemini-2.0-pro-exp-02-05">Gemini 2.0 Pro Experimental</option>
                <option value="gemini-1.5-pro">Gemini 1.5 Pro</option>
              </select>
            </div>

            {/* API Key */}
            <div className="space-y-2">
              <label className="text-sm font-semibold text-slate-300 block">Gemini API Key</label>
              <div className="relative">
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="AIzaSy..."
                  className="w-full bg-slate-900/60 border border-slate-800 rounded-xl pl-10 pr-4 py-3 text-slate-200 focus:outline-none focus:border-indigo-500 transition-all font-mono text-sm"
                />
                <Shield className="absolute left-3.5 top-3.5 w-4.5 h-4.5 text-slate-500" />
              </div>
              <p className="text-xs text-slate-500">
                Your keys are saved in local memory environment variables and never shared. Leave unchanged to keep the active keys.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4 pt-2">
            <button
              type="submit"
              disabled={saving}
              className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:from-indigo-800 disabled:to-slate-800 text-white font-medium px-6 py-2.5 rounded-xl shadow-lg shadow-indigo-900/20 hover:shadow-indigo-600/25 transition-all text-sm flex items-center gap-2"
            >
              {saving ? 'Saving...' : 'Save Configuration'}
            </button>

            {saveSuccess && (
              <span className="text-emerald-400 text-sm flex items-center gap-1.5 animate-pulse">
                <CheckCircle className="w-4 h-4" /> Config saved!
              </span>
            )}
          </div>
        </form>

        {/* Diagnostics & Connection Test */}
        <div className="glass-panel p-6 rounded-2xl space-y-6">
          <h2 className="text-xl font-semibold text-white flex items-center gap-2 border-b border-slate-800 pb-3">
            <Shield className="w-5 h-5 text-indigo-400" />
            Diagnostics Console
          </h2>

          <div className="space-y-4">
            <p className="text-sm text-slate-400 leading-relaxed">
              Verify your API key credentials and check connection speed to Google Gemini hosting servers.
            </p>

            <button
              type="button"
              onClick={handleTestConnection}
              disabled={testing}
              className="w-full bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-xl px-4 py-3 text-slate-200 hover:text-white transition-all text-sm font-medium flex items-center justify-center gap-2"
            >
              {testing ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin text-slate-400" />
                  Pinging Gemini...
                </>
              ) : (
                <>
                  <RefreshCw className="w-4 h-4 text-slate-400" />
                  Test API Connection
                </>
              )}
            </button>

            {testResult.status && (
              <div
                className={`p-4 rounded-xl border flex gap-3 text-sm leading-relaxed ${
                  testResult.status === 'success'
                    ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-300'
                    : 'bg-rose-500/10 border-rose-500/20 text-rose-300'
                }`}
              >
                {testResult.status === 'success' ? (
                  <CheckCircle className="w-5 h-5 text-emerald-400 flex-shrink-0" />
                ) : (
                  <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
                )}
                <div>
                  <span className="font-semibold block">
                    {testResult.status === 'success' ? 'Connection Verified' : 'Connection Failed'}
                  </span>
                  <span className="text-xs opacity-90 mt-1 block leading-normal">{testResult.message}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
