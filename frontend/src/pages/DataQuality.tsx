import React, { useState, useEffect } from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { qualityApi } from '../services/api';
import {
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  HelpCircle,
  Copy,
  Table,
  Lightbulb,
  Sparkles,
  ArrowRight,
  TrendingDown,
} from 'lucide-react';
import type { QualityReport } from '../types';

export const DataQuality: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();
  const [report, setReport] = useState<QualityReport | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!activeDataset) return;

    setIsLoading(true);
    setError(null);

    qualityApi
      .report(activeDataset.dataset_id)
      .then((res) => {
        setReport(res.data);
      })
      .catch((err) => {
        setError(err.message || 'Failed to load quality audit');
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, [activeDataset]);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-beige">
        <div>
          <h1 className="heading-lg text-navy">Data Quality & Hygiene Audit</h1>
          <p className="text-navy/60 text-sm mt-1">
            Exhaustive structural integrity checks, missing data analysis, and hygiene scoring.
          </p>
        </div>

        {/* Dataset Selector */}
        {datasets.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-navy/50 font-medium">Dataset:</span>
            <select
              value={activeDataset?.dataset_id || ''}
              onChange={(e) => {
                const ds = datasets.find((d) => d.dataset_id === e.target.value);
                if (ds) setActiveDataset(ds);
              }}
              className="select text-xs py-1.5 font-semibold bg-white"
            >
              {datasets.map((d) => (
                <option key={d.dataset_id} value={d.dataset_id}>
                  {d.filename}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {isLoading && (
        <div className="p-12 text-center text-navy/50 text-sm">
          Auditing dataset schema and integrity...
        </div>
      )}

      {error && (
        <div className="p-4 bg-coral/10 border border-coral/30 rounded-xl text-coral text-sm">
          {error}
        </div>
      )}

      {report && !isLoading && (
        <div className="space-y-6 animate-fade-in">
          {/* Quality Score Hero Card */}
          <div className="card p-6 bg-forest text-ivory flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="space-y-2">
              <div className="text-xs uppercase tracking-wider text-ivory/60 font-semibold">
                Overall Dataset Health
              </div>
              <h2 className="text-2xl font-bold">
                {report.quality_score >= 80
                  ? 'Excellent Structural Integrity'
                  : report.quality_score >= 60
                  ? 'Moderate Data Quality'
                  : 'Critical Hygiene Problems Detected'}
              </h2>
              <p className="text-xs text-ivory/80 max-w-xl leading-relaxed">
                Evaluated against missingness ratios, record duplicate density, cardinality traps, and schema consistency.
              </p>
            </div>

            <div className="flex items-center gap-4 bg-white/10 p-4 px-6 rounded-2xl border border-white/15">
              <div className="text-right">
                <div className="text-4xl font-extrabold text-ivory">
                  {report.quality_score}%
                </div>
                <div className="text-[10px] text-ivory/60 uppercase font-semibold">
                  Quality Index
                </div>
              </div>
              <ShieldCheck className="w-10 h-10 text-coral" />
            </div>
          </div>

          {/* Quick Issue Stats */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="card p-4">
              <div className="text-label">Total Rows</div>
              <div className="text-2xl font-bold text-navy mt-1">
                {report.total_rows.toLocaleString()}
              </div>
            </div>
            <div className="card p-4">
              <div className="text-label">Duplicate Rows</div>
              <div className={`text-2xl font-bold mt-1 ${report.duplicate_rows > 0 ? 'text-coral' : 'text-forest'}`}>
                {report.duplicate_rows}
              </div>
            </div>
            <div className="card p-4">
              <div className="text-label">Empty Columns</div>
              <div className="text-2xl font-bold text-navy mt-1">
                {report.empty_columns.length}
              </div>
            </div>
            <div className="card p-4">
              <div className="text-label">Constant Columns</div>
              <div className="text-2xl font-bold text-navy mt-1">
                {report.constant_columns.length}
              </div>
            </div>
          </div>

          {/* AI Recommendations */}
          <div className="card p-5 space-y-3 border-l-4 border-l-coral">
            <div className="flex items-center gap-2 text-navy font-bold text-sm">
              <Lightbulb className="w-4 h-4 text-coral" />
              <span>Sanitation & Preparation Recommendations</span>
            </div>
            <ul className="space-y-2">
              {report.recommendations.map((rec, i) => (
                <li key={i} className="text-xs text-navy/80 flex items-start gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-coral mt-1.5 flex-shrink-0" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Per-Column Quality Breakdown Table */}
          <div className="card p-5 space-y-4">
            <h3 className="heading-sm text-navy flex items-center gap-2">
              <Table className="w-4 h-4 text-navy/60" />
              <span>Column-by-Column Integrity Breakdown</span>
            </h3>

            <div className="overflow-x-auto border border-beige rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-beige/40 text-navy font-semibold border-b border-beige">
                  <tr>
                    <th className="p-3">Column Name</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Missing Values</th>
                    <th className="p-3">Missing %</th>
                    <th className="p-3">Unique Values</th>
                    <th className="p-3">Constant</th>
                    <th className="p-3">Quality Score</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-beige/60">
                  {report.column_quality.map((cq) => (
                    <tr key={cq.column} className="hover:bg-beige/10">
                      <td className="p-3 font-semibold text-navy">{cq.column}</td>
                      <td className="p-3 font-mono text-[11px] text-navy/60">{cq.dtype}</td>
                      <td className="p-3 text-navy/80">{cq.missing_count}</td>
                      <td className="p-3">
                        <span
                          className={`font-semibold ${
                            cq.missing_pct > 15
                              ? 'text-coral'
                              : cq.missing_pct > 0
                              ? 'text-purple'
                              : 'text-forest'
                          }`}
                        >
                          {cq.missing_pct}%
                        </span>
                      </td>
                      <td className="p-3 text-navy/80">{cq.unique_count}</td>
                      <td className="p-3">
                        {cq.is_constant ? (
                          <span className="badge-coral text-[10px]">Yes</span>
                        ) : (
                          <span className="text-navy/40">No</span>
                        )}
                      </td>
                      <td className="p-3">
                        <span
                          className={`badge ${
                            cq.quality_score >= 80
                              ? 'badge-green'
                              : cq.quality_score >= 50
                              ? 'badge-navy'
                              : 'badge-coral'
                          }`}
                        >
                          {cq.quality_score}%
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
