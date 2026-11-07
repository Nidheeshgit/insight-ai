import React from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { datasetApi } from '../services/api';
import { useNavigate, Link } from 'react-router-dom';
import {
  Database,
  Trash2,
  Bot,
  BarChart3,
  ShieldCheck,
  UploadCloud,
  FileSpreadsheet,
  Clock,
  ArrowRight,
} from 'lucide-react';

export const Datasets: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset, removeDataset } = useDatasetStore();
  const navigate = useNavigate();

  const handleDelete = async (id: string, name: string) => {
    if (!window.confirm(`Are you sure you want to delete dataset "${name}"?`)) return;

    try {
      await datasetApi.delete(id);
      removeDataset(id);
    } catch (err: unknown) {
      alert(`Failed to delete dataset: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-beige">
        <div>
          <h1 className="heading-lg text-navy">My Datasets</h1>
          <p className="text-navy/60 text-sm mt-1">
            Manage your persistent Parquet stores, DuckDB tables, and dataset metadata.
          </p>
        </div>

        <Link to="/upload" className="btn-coral flex items-center gap-2 text-xs shadow-sm">
          <UploadCloud className="w-4 h-4" />
          <span>Upload Dataset</span>
        </Link>
      </div>

      {datasets.length === 0 ? (
        <div className="card p-12 text-center text-navy/50 space-y-4">
          <Database className="w-12 h-12 text-beige mx-auto stroke-1" />
          <h3 className="font-semibold text-navy text-sm">No datasets registered</h3>
          <p className="text-xs text-navy/50 max-w-sm mx-auto">
            Upload CSV or Excel files to store them persistently in Parquet format and register them for SQL and AI.
          </p>
          <Link to="/upload" className="btn-coral inline-flex text-xs">
            Upload Dataset
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {datasets.map((d) => {
            const isActive = activeDataset?.dataset_id === d.dataset_id;

            return (
              <div
                key={d.dataset_id}
                className={`card p-5 space-y-4 hover:border-navy/40 transition-all flex flex-col justify-between ${
                  isActive ? 'border-coral/60 ring-1 ring-coral/40 bg-coral/[0.02]' : ''
                }`}
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div className="w-9 h-9 rounded-lg bg-navy/5 text-navy flex items-center justify-center flex-shrink-0">
                        <FileSpreadsheet className="w-5 h-5 text-forest" />
                      </div>
                      <div className="min-w-0">
                        <h3 className="font-semibold text-sm text-navy truncate" title={d.filename}>
                          {d.filename}
                        </h3>
                        <div className="text-[10px] text-navy/40 flex items-center gap-1 mt-0.5">
                          <Clock className="w-3 h-3" />
                          <span>{new Date(d.upload_time).toLocaleDateString()}</span>
                        </div>
                      </div>
                    </div>

                    {isActive && (
                      <span className="badge-coral text-[10px] font-bold">Active</span>
                    )}
                  </div>

                  {/* Metrics */}
                  <div className="grid grid-cols-3 gap-2 p-2.5 bg-beige/20 rounded-lg text-xs">
                    <div>
                      <div className="text-[10px] text-navy/40 uppercase">Rows</div>
                      <div className="font-semibold text-navy mt-0.5">
                        {d.rows.toLocaleString()}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] text-navy/40 uppercase">Cols</div>
                      <div className="font-semibold text-navy mt-0.5">{d.columns}</div>
                    </div>
                    <div>
                      <div className="text-[10px] text-navy/40 uppercase">Quality</div>
                      <div className="font-semibold text-forest mt-0.5">
                        {d.quality_score}%
                      </div>
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="pt-3 border-t border-beige flex items-center justify-between text-xs">
                  <button
                    onClick={() => {
                      setActiveDataset(d);
                      navigate('/analyst');
                    }}
                    className="btn-ghost px-2.5 py-1 text-navy hover:text-coral flex items-center gap-1 font-semibold"
                  >
                    <Bot className="w-3.5 h-3.5" />
                    <span>Analyze</span>
                  </button>

                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => {
                        setActiveDataset(d);
                        navigate('/visualizations');
                      }}
                      className="p-1.5 text-navy/60 hover:text-navy rounded hover:bg-beige/40 transition-colors"
                      title="Open in Visualizations"
                    >
                      <BarChart3 className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => {
                        setActiveDataset(d);
                        navigate('/quality');
                      }}
                      className="p-1.5 text-navy/60 hover:text-navy rounded hover:bg-beige/40 transition-colors"
                      title="Data Quality Audit"
                    >
                      <ShieldCheck className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDelete(d.dataset_id, d.filename)}
                      className="p-1.5 text-coral/70 hover:text-coral rounded hover:bg-coral/10 transition-colors"
                      title="Delete Dataset"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
