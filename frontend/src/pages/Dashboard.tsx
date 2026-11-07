import React from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { useSessionStore } from '../store/sessionStore';
import { Link, useNavigate } from 'react-router-dom';
import {
  Database,
  TableProperties,
  Columns,
  ShieldCheck,
  UploadCloud,
  Bot,
  Code2,
  BarChart3,
  ArrowRight,
  Sparkles,
  Clock,
  CheckCircle2,
} from 'lucide-react';

export const Dashboard: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();
  const { messages } = useSessionStore();
  const navigate = useNavigate();

  // Aggregate stats
  const totalDatasets = datasets.length;
  const totalRows = datasets.reduce((acc, d) => acc + (d.rows || 0), 0);
  const totalColumns = datasets.reduce((acc, d) => acc + (d.columns || 0), 0);
  const avgQuality =
    totalDatasets > 0
      ? (
          datasets.reduce((acc, d) => acc + (d.quality_score || 100), 0) / totalDatasets
        ).toFixed(1)
      : '100';

  // Recent AI insights (from assistant chat messages)
  const recentInsights = messages
    .filter((m) => m.role === 'assistant')
    .slice(-3)
    .reverse();

  return (
    <div className="space-y-8">
      {/* Hero Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 pb-2 border-b border-beige">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-navy">
            Your data, understood.
          </h1>
          <p className="text-navy/60 text-sm mt-1">
            Turn raw datasets into meaningful decisions with autonomous intelligence.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/upload" className="btn-coral flex items-center gap-2 text-sm shadow-sm">
            <UploadCloud className="w-4 h-4" />
            <span>Upload Dataset</span>
          </Link>
          <Link to="/analyst" className="btn-primary flex items-center gap-2 text-sm shadow-sm">
            <Bot className="w-4 h-4 text-coral" />
            <span>Ask Analyst</span>
          </Link>
        </div>
      </div>

      {/* Primary KPI Cards (Navy & Creamy Ivory dominant) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Datasets */}
        <div className="card p-5 hover:border-navy/30 transition-all flex items-center justify-between">
          <div>
            <div className="text-label">Total Datasets</div>
            <div className="text-3xl font-bold text-navy mt-1">{totalDatasets}</div>
            <div className="text-[11px] text-navy/50 mt-1">Active data models</div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-beige/50 flex items-center justify-center text-navy">
            <Database className="w-6 h-6" />
          </div>
        </div>

        {/* Total Rows */}
        <div className="card p-5 hover:border-navy/30 transition-all flex items-center justify-between">
          <div>
            <div className="text-label">Total Rows Analyzed</div>
            <div className="text-3xl font-bold text-navy mt-1">
              {totalRows.toLocaleString()}
            </div>
            <div className="text-[11px] text-navy/50 mt-1">Across all tables</div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-forest/10 flex items-center justify-center text-forest">
            <TableProperties className="w-6 h-6" />
          </div>
        </div>

        {/* Total Columns */}
        <div className="card p-5 hover:border-navy/30 transition-all flex items-center justify-between">
          <div>
            <div className="text-label">Total Features / Columns</div>
            <div className="text-3xl font-bold text-navy mt-1">{totalColumns}</div>
            <div className="text-[11px] text-navy/50 mt-1">Structured data dimensions</div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-purple/10 flex items-center justify-center text-purple">
            <Columns className="w-6 h-6" />
          </div>
        </div>

        {/* Data Quality Score */}
        <div className="card p-5 hover:border-navy/30 transition-all flex items-center justify-between border-l-4 border-l-forest">
          <div>
            <div className="text-label">Data Quality Score</div>
            <div className="text-3xl font-bold text-forest mt-1">{avgQuality}%</div>
            <div className="text-[11px] text-navy/50 mt-1">Completeness & hygiene</div>
          </div>
          <div className="w-12 h-12 rounded-xl bg-forest/10 flex items-center justify-center text-forest">
            <ShieldCheck className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Quick Actions Grid */}
      <div className="space-y-3">
        <h2 className="text-sm font-bold text-navy uppercase tracking-wider">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link
            to="/analyst"
            className="card p-5 group hover:border-coral transition-all cursor-pointer relative overflow-hidden"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-coral/10 text-coral flex items-center justify-center group-hover:bg-coral group-hover:text-white transition-colors">
                <Bot className="w-5 h-5" />
              </div>
              <div className="flex-1">
                <div className="text-sm font-semibold text-navy group-hover:text-coral transition-colors flex items-center justify-between">
                  <span>Chat with AI Analyst</span>
                  <ArrowRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="text-xs text-navy/60 mt-0.5">
                  Natural language inquiries & automated charts
                </div>
              </div>
            </div>
          </Link>

          <Link
            to="/sql"
            className="card p-5 group hover:border-purple transition-all cursor-pointer"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple/10 text-purple flex items-center justify-center group-hover:bg-purple group-hover:text-white transition-colors">
                <Code2 className="w-5 h-5" />
              </div>
              <div className="flex-1">
                <div className="text-sm font-semibold text-navy group-hover:text-purple transition-colors flex items-center justify-between">
                  <span>SQL Workspace</span>
                  <ArrowRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="text-xs text-navy/60 mt-0.5">
                  Execute high-performance DuckDB analytical queries
                </div>
              </div>
            </div>
          </Link>

          <Link
            to="/visualizations"
            className="card p-5 group hover:border-forest transition-all cursor-pointer"
          >
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-forest/10 text-forest flex items-center justify-center group-hover:bg-forest group-hover:text-white transition-colors">
                <BarChart3 className="w-5 h-5" />
              </div>
              <div className="flex-1">
                <div className="text-sm font-semibold text-navy group-hover:text-forest transition-colors flex items-center justify-between">
                  <span>Visualizations Studio</span>
                  <ArrowRight className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                </div>
                <div className="text-xs text-navy/60 mt-0.5">
                  Build custom charts and cross-column comparisons
                </div>
              </div>
            </div>
          </Link>
        </div>
      </div>

      {/* Main Two-Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Datasets (2 Cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-navy uppercase tracking-wider">
              Recent Datasets
            </h2>
            <Link to="/datasets" className="text-xs font-semibold text-navy hover:text-coral transition-colors flex items-center gap-1">
              <span>View all ({totalDatasets})</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          {datasets.length === 0 ? (
            <div className="card p-10 text-center space-y-4">
              <div className="w-14 h-14 rounded-2xl bg-beige/60 text-navy flex items-center justify-center mx-auto">
                <UploadCloud className="w-7 h-7" />
              </div>
              <div>
                <h3 className="font-semibold text-navy text-base">No datasets uploaded yet</h3>
                <p className="text-xs text-navy/60 max-w-sm mx-auto mt-1">
                  Upload a CSV or Excel file to unlock automated insights, statistical analysis, and interactive visualizations.
                </p>
              </div>
              <Link to="/upload" className="btn-coral inline-flex text-xs">
                Upload your first dataset
              </Link>
            </div>
          ) : (
            <div className="card divide-y divide-beige overflow-hidden">
              {datasets.slice(0, 5).map((d) => (
                <div
                  key={d.dataset_id}
                  className="p-4 hover:bg-beige/20 transition-colors flex items-center justify-between gap-4"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-9 h-9 rounded-lg bg-navy/5 text-navy flex items-center justify-center flex-shrink-0">
                      <Database className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <div className="font-semibold text-sm text-navy truncate">
                        {d.filename}
                      </div>
                      <div className="text-xs text-navy/50 flex items-center gap-3 mt-0.5">
                        <span>{d.rows.toLocaleString()} rows</span>
                        <span>•</span>
                        <span>{d.columns} columns</span>
                        <span>•</span>
                        <span>Quality: {d.quality_score}%</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 flex-shrink-0">
                    <button
                      onClick={() => {
                        setActiveDataset(d);
                        navigate('/analyst');
                      }}
                      className="btn-ghost text-xs px-2.5 py-1 text-navy hover:text-coral"
                    >
                      Analyze
                    </button>
                    <button
                      onClick={() => {
                        setActiveDataset(d);
                        navigate('/quality');
                      }}
                      className="btn-outline text-xs px-2.5 py-1"
                    >
                      Audit
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Recent Insights & Activity (1 Col) */}
        <div className="space-y-4">
          <h2 className="text-sm font-bold text-navy uppercase tracking-wider">
            Recent Intelligence
          </h2>

          <div className="card p-5 space-y-4">
            {recentInsights.length === 0 ? (
              <div className="text-center py-6 text-navy/50 text-xs">
                <Sparkles className="w-8 h-8 text-coral/40 mx-auto mb-2" />
                No analysis performed yet in this session. Ask the AI Analyst a question to see insights summarized here.
              </div>
            ) : (
              recentInsights.map((msg, i) => (
                <div key={i} className="space-y-1.5 pb-3 border-b border-beige last:border-b-0 last:pb-0">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-coral">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Analysis Result</span>
                  </div>
                  <p className="text-xs text-navy/80 line-clamp-3 leading-relaxed">
                    {msg.content}
                  </p>
                  <div className="text-[10px] text-navy/40 flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    <span>Recent query</span>
                  </div>
                </div>
              ))
            )}

            <Link
              to="/history"
              className="w-full btn-outline justify-center text-xs flex items-center gap-1.5 mt-2"
            >
              <span>View Full History</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
