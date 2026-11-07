import React, { useState } from 'react';
import { useSessionStore } from '../store/sessionStore';
import { useDatasetStore } from '../store/datasetStore';
import {
  Settings as SettingsIcon,
  Cpu,
  Database,
  Trash2,
  RefreshCw,
  CheckCircle2,
  Info,
  Key,
} from 'lucide-react';

export const Settings: React.FC = () => {
  const { sessionId, resetSession, clearHistory } = useSessionStore();
  const { datasets } = useDatasetStore();
  const [copiedSession, setCopiedSession] = useState(false);

  const copySessionId = () => {
    navigator.clipboard.writeText(sessionId);
    setCopiedSession(true);
    setTimeout(() => setCopiedSession(false), 2000);
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      {/* Header */}
      <div>
        <h1 className="heading-lg text-navy">Application Configuration</h1>
        <p className="text-navy/60 text-sm mt-1">
          Review system parameters, intelligence models, persistent storage, and runtime state.
        </p>
      </div>

      <div className="space-y-6">
        {/* Model & AI Engine */}
        <div className="card p-6 space-y-4">
          <div className="flex items-center gap-2 text-sm font-bold text-navy">
            <Cpu className="w-5 h-5 text-coral" />
            <span>AI Reasoning & Execution Engine</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-3 bg-beige/20 rounded-lg space-y-1">
              <span className="text-navy/50 text-[10px] uppercase font-semibold">LLM Provider</span>
              <div className="font-bold text-navy text-sm">Groq Cloud API</div>
              <div className="text-navy/60">Sub-second streaming inference with function calling</div>
            </div>

            <div className="p-3 bg-beige/20 rounded-lg space-y-1">
              <span className="text-navy/50 text-[10px] uppercase font-semibold">Configured Model</span>
              <div className="font-bold text-navy text-sm">llama-3.3-70b-versatile</div>
              <div className="text-navy/60">Configurable dynamically via backend `.env`</div>
            </div>
          </div>
        </div>

        {/* Database & Analytics */}
        <div className="card p-6 space-y-4">
          <div className="flex items-center gap-2 text-sm font-bold text-navy">
            <Database className="w-5 h-5 text-purple" />
            <span>Analytical Engine & Persistence</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-3 bg-beige/20 rounded-lg space-y-1">
              <span className="text-navy/50 text-[10px] uppercase font-semibold">SQL Engine</span>
              <div className="font-bold text-navy text-sm">DuckDB Embedded</div>
              <div className="text-navy/60">Columnar vector execution</div>
            </div>

            <div className="p-3 bg-beige/20 rounded-lg space-y-1">
              <span className="text-navy/50 text-[10px] uppercase font-semibold">Metadata Store</span>
              <div className="font-bold text-navy text-sm">SQLite (SQLAlchemy)</div>
              <div className="text-navy/60">insight_ai_meta.db</div>
            </div>

            <div className="p-3 bg-beige/20 rounded-lg space-y-1">
              <span className="text-navy/50 text-[10px] uppercase font-semibold">File Storage</span>
              <div className="font-bold text-navy text-sm">Parquet FastIO</div>
              <div className="text-navy/60">{datasets.length} files on disk</div>
            </div>
          </div>
        </div>

        {/* Session & Memory Management */}
        <div className="card p-6 space-y-4">
          <div className="flex items-center gap-2 text-sm font-bold text-navy">
            <Key className="w-5 h-5 text-forest" />
            <span>Session Memory Management</span>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-3 bg-beige/20 rounded-lg">
            <div className="space-y-0.5">
              <span className="text-[10px] text-navy/50 uppercase font-semibold">Active Session UUID</span>
              <div className="font-mono text-xs font-semibold text-navy break-all">{sessionId}</div>
            </div>
            <button
              onClick={copySessionId}
              className="btn-outline text-xs py-1 px-3 self-start sm:self-auto"
            >
              {copiedSession ? 'Copied!' : 'Copy UUID'}
            </button>
          </div>

          <div className="flex items-center gap-3 pt-2">
            <button
              onClick={() => {
                if (window.confirm('Reset this session? This generates a fresh conversation context.')) {
                  resetSession();
                }
              }}
              className="btn-outline text-xs flex items-center gap-1.5"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Reset Session Context</span>
            </button>

            <button
              onClick={() => {
                if (window.confirm('Clear all conversation messages in current session?')) {
                  clearHistory();
                }
              }}
              className="btn-ghost text-xs text-coral hover:bg-coral/10 flex items-center gap-1.5"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Purge Message History</span>
            </button>
          </div>
        </div>

        {/* Brand Information */}
        <div className="p-4 bg-navy text-ivory rounded-xl flex items-center justify-between text-xs">
          <div>
            <div className="font-bold text-sm">INSIGHT AI — v2.0 Production</div>
            <div className="text-ivory/60 mt-0.5">
              Two colors do 90% of the work. One unexpected color does the other 10%.
            </div>
          </div>
          <div className="text-[11px] text-coral font-semibold">Groq & DuckDB Powered</div>
        </div>
      </div>
    </div>
  );
};
