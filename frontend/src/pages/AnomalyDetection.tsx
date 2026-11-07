import React, { useState, useEffect } from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { anomalyApi, visualizationApi } from '../services/api';
import { PlotlyChart } from '../components/visualization/PlotlyChart';
import {
  AlertTriangle,
  Activity,
  Play,
  ShieldAlert,
  ArrowRight,
  TrendingDown,
  Info,
} from 'lucide-react';
import type { AnomalyResult } from '../types';

export const AnomalyDetection: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();

  const [numericColumns, setNumericColumns] = useState<string[]>([]);
  const [selectedColumn, setSelectedColumn] = useState<string>('');
  const [method, setMethod] = useState<'iqr' | 'zscore'>('iqr');
  const [threshold, setThreshold] = useState<number>(3.0);

  const [isDetecting, setIsDetecting] = useState(false);
  const [result, setResult] = useState<AnomalyResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Fetch numeric columns
  useEffect(() => {
    if (!activeDataset) return;

    visualizationApi
      .columns(activeDataset.dataset_id)
      .then((res) => {
        setNumericColumns(res.data.numeric);
        if (res.data.numeric.length > 0) {
          setSelectedColumn(res.data.numeric[0]);
        }
      })
      .catch((err) => {
        console.error('Failed to get numeric columns:', err);
      });
  }, [activeDataset]);

  const handleDetect = async () => {
    if (!activeDataset || !selectedColumn) return;

    setIsDetecting(true);
    setError(null);

    try {
      const res = await anomalyApi.detect({
        dataset_id: activeDataset.dataset_id,
        column: selectedColumn,
        method,
        threshold: method === 'zscore' ? threshold : undefined,
      });

      setResult(res.data);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Anomaly detection failed';
      setError(msg);
    } finally {
      setIsDetecting(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="heading-lg text-navy">Explainable Anomaly Detection</h1>
        <p className="text-navy/60 text-sm mt-1">
          Detect and contextualize statistical outliers using Interquartile Range (IQR) and Z-score models.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Configuration Form */}
        <div className="card p-6 space-y-5">
          <div className="space-y-1.5">
            <label className="text-label">Active Dataset</label>
            <select
              value={activeDataset?.dataset_id || ''}
              onChange={(e) => {
                const ds = datasets.find((d) => d.dataset_id === e.target.value);
                if (ds) setActiveDataset(ds);
              }}
              className="w-full select text-xs py-2 bg-beige/20 font-medium"
            >
              {datasets.map((d) => (
                <option key={d.dataset_id} value={d.dataset_id}>
                  {d.filename}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1.5">
            <label className="text-label">Numeric Target Column</label>
            <select
              value={selectedColumn}
              onChange={(e) => setSelectedColumn(e.target.value)}
              className="w-full select text-xs py-2"
            >
              {numericColumns.map((col) => (
                <option key={col} value={col}>
                  {col}
                </option>
              ))}
            </select>
          </div>

          {/* Method Selection */}
          <div className="space-y-2">
            <label className="text-label">Detection Algorithm</label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setMethod('iqr')}
                className={`p-3 rounded-lg border text-xs font-semibold text-left transition-all ${
                  method === 'iqr'
                    ? 'border-coral bg-coral/10 text-coral shadow-sm'
                    : 'border-beige text-navy/70 hover:bg-beige/20'
                }`}
              >
                <div className="font-bold">IQR Method</div>
                <div className="text-[10px] text-navy/50 font-normal mt-0.5">
                  1.5 × Interquartile range (robust)
                </div>
              </button>

              <button
                type="button"
                onClick={() => setMethod('zscore')}
                className={`p-3 rounded-lg border text-xs font-semibold text-left transition-all ${
                  method === 'zscore'
                    ? 'border-purple bg-purple/10 text-purple shadow-sm'
                    : 'border-beige text-navy/70 hover:bg-beige/20'
                }`}
              >
                <div className="font-bold">Z-Score</div>
                <div className="text-[10px] text-navy/50 font-normal mt-0.5">
                  Standard deviations from mean
                </div>
              </button>
            </div>
          </div>

          {/* Threshold input if Z-score */}
          {method === 'zscore' && (
            <div className="space-y-1.5 animate-fade-in">
              <div className="flex justify-between items-center">
                <label className="text-label">Z-Score Threshold (σ)</label>
                <span className="text-xs font-bold text-purple">{threshold}σ</span>
              </div>
              <input
                type="range"
                min="1.5"
                max="5.0"
                step="0.1"
                value={threshold}
                onChange={(e) => setThreshold(parseFloat(e.target.value))}
                className="w-full accent-purple cursor-pointer"
              />
            </div>
          )}

          <button
            onClick={handleDetect}
            disabled={isDetecting || !selectedColumn}
            className="w-full btn-coral justify-center text-xs py-2.5 flex items-center gap-2 shadow-sm"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>{isDetecting ? 'Running Statistical Audit...' : 'Execute Anomaly Scan'}</span>
          </button>

          {error && (
            <div className="p-3 bg-coral/10 border border-coral/30 rounded-lg text-xs text-coral">
              {error}
            </div>
          )}
        </div>

        {/* Right: Results & Scatter Plot */}
        <div className="lg:col-span-2 space-y-6">
          {result ? (
            <div className="space-y-6 animate-fade-in">
              {/* Summary Metrics */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="card p-4">
                  <div className="text-label">Anomalies Detected</div>
                  <div
                    className={`text-2xl font-bold mt-1 ${
                      result.anomaly_count > 0 ? 'text-coral' : 'text-forest'
                    }`}
                  >
                    {result.anomaly_count}
                  </div>
                </div>

                <div className="card p-4">
                  <div className="text-label">Anomaly Rate</div>
                  <div className="text-2xl font-bold text-navy mt-1">
                    {result.anomaly_percentage}%
                  </div>
                </div>

                <div className="card p-4">
                  <div className="text-label">Lower Limit</div>
                  <div className="text-xl font-bold text-navy mt-1 font-mono">
                    {result.normal_range.lower.toFixed(2)}
                  </div>
                </div>

                <div className="card p-4">
                  <div className="text-label">Upper Limit</div>
                  <div className="text-xl font-bold text-navy mt-1 font-mono">
                    {result.normal_range.upper.toFixed(2)}
                  </div>
                </div>
              </div>

              {/* Anomaly Chart */}
              {result.chart_data && (
                <div className="card p-5 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-label">Outlier Distribution Graph</span>
                    <span className="text-xs text-coral font-medium">
                      ✕ Anomalies flagged in Coral
                    </span>
                  </div>
                  <PlotlyChart chartJson={result.chart_data} />
                </div>
              )}

              {/* Anomaly Records Table */}
              <div className="card p-5 space-y-3">
                <h3 className="heading-sm text-navy">
                  Detected Anomalous Entries ({result.anomalies.length})
                </h3>

                {result.anomalies.length === 0 ? (
                  <div className="p-6 text-center text-forest text-xs font-medium">
                    ✓ All values within standard statistical bounds. No anomalies detected.
                  </div>
                ) : (
                  <div className="overflow-x-auto border border-beige rounded-lg max-h-64">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-beige/40 text-navy font-semibold sticky top-0">
                        <tr>
                          <th className="p-2.5">Row Index</th>
                          <th className="p-2.5">Observed Value</th>
                          <th className="p-2.5">Detection Reason</th>
                          <th className="p-2.5">Deviation Score</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-beige/60">
                        {result.anomalies.map((a, i) => (
                          <tr key={i} className="hover:bg-coral/5">
                            <td className="p-2.5 font-mono text-navy/60">#{a.index}</td>
                            <td className="p-2.5 font-bold text-coral font-mono">{a.value}</td>
                            <td className="p-2.5 text-navy/80">{a.reason}</td>
                            <td className="p-2.5 font-mono text-navy/60">{a.score}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="card p-12 text-center text-navy/40 space-y-2">
              <ShieldAlert className="w-12 h-12 mx-auto stroke-1 text-beige" />
              <p className="text-xs">
                Select a column and algorithm on the left to start anomaly scanning.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
