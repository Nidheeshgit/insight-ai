import React, { useState } from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { sqlApi } from '../services/api';
import {
  Code2,
  Play,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  Clock,
  Database,
  Copy,
  Table,
} from 'lucide-react';
import type { SQLResult } from '../types';

export const SQLWorkspace: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();

  const [sqlQuery, setSqlQuery] = useState<string>(
    'SELECT *\nFROM dataset\nLIMIT 10;'
  );
  const [naturalQuestion, setNaturalQuestion] = useState<string>('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);
  const [aiExplanation, setAiExplanation] = useState<string | null>(null);

  const [queryResult, setQueryResult] = useState<SQLResult | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [queryHistory, setQueryHistory] = useState<string[]>([
    'SELECT * FROM dataset LIMIT 10;',
  ]);

  const handleGenerateSQL = async () => {
    if (!activeDataset || !naturalQuestion.trim()) return;

    setIsGenerating(true);
    setErrorMessage(null);
    setAiExplanation(null);

    try {
      const res = await sqlApi.generate({
        dataset_id: activeDataset.dataset_id,
        question: naturalQuestion,
      });

      if (res.data.sql) {
        setSqlQuery(res.data.sql);
        setAiExplanation(res.data.explanation);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to generate SQL';
      setErrorMessage(msg);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleExecute = async () => {
    if (!activeDataset || !sqlQuery.trim()) return;

    setIsExecuting(true);
    setErrorMessage(null);

    try {
      // Validate first
      const valRes = await sqlApi.validate(sqlQuery);
      if (!valRes.data.safe) {
        throw new Error(valRes.data.error || 'Only SELECT queries are permitted in this workspace.');
      }

      const res = await sqlApi.execute({
        dataset_id: activeDataset.dataset_id,
        sql: sqlQuery,
      });

      setQueryResult(res.data);

      // Add to local query history if not already present
      if (!queryHistory.includes(sqlQuery)) {
        setQueryHistory((prev) => [sqlQuery, ...prev.slice(0, 9)]);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Execution failed';
      setErrorMessage(msg);
      setQueryResult(null);
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-beige">
        <div>
          <h1 className="heading-lg text-navy">DuckDB SQL Analytics Engine</h1>
          <p className="text-navy/60 text-sm mt-1">
            Execute in-process analytical SQL with millisecond-speed aggregation and vectorization.
          </p>
        </div>

        {datasets.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-navy/50 font-medium">Query Table:</span>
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
                  {d.filename} (`dataset`)
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* AI Prompt Input Bar */}
      <div className="card p-4 space-y-3 bg-purple/5 border-purple/20">
        <div className="flex items-center gap-2 text-xs font-bold text-purple">
          <Sparkles className="w-4 h-4" />
          <span>AI Natural Language to DuckDB SQL</span>
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleGenerateSQL();
          }}
          className="flex gap-2"
        >
          <input
            type="text"
            value={naturalQuestion}
            onChange={(e) => setNaturalQuestion(e.target.value)}
            placeholder="e.g. Find the top 5 regions by total revenue, ordered descending..."
            className="flex-1 input text-xs bg-white"
            disabled={isGenerating || !activeDataset}
          />
          <button
            type="submit"
            disabled={isGenerating || !naturalQuestion.trim() || !activeDataset}
            className="btn-purple text-xs px-4 flex items-center gap-1.5 shadow-sm"
          >
            <span>{isGenerating ? 'Synthesizing...' : 'Generate SQL'}</span>
          </button>
        </form>

        {aiExplanation && (
          <div className="text-xs text-navy/70 p-2.5 bg-white/80 rounded-lg border border-purple/20 flex items-start gap-2 animate-fade-in">
            <span className="font-semibold text-purple">Rationale:</span>
            <span>{aiExplanation}</span>
          </div>
        )}
      </div>

      {/* SQL Editor Area */}
      <div className="card overflow-hidden shadow-card">
        <div className="p-3 bg-navy text-ivory flex items-center justify-between text-xs border-b border-navy/40">
          <div className="flex items-center gap-2">
            <Code2 className="w-4 h-4 text-coral" />
            <span className="font-mono font-semibold">sql_query.sql</span>
            <span className="text-[10px] text-ivory/50">Table name: `dataset`</span>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={handleExecute}
              disabled={isExecuting || !activeDataset}
              className="btn-coral text-xs py-1 px-3 flex items-center gap-1.5 font-semibold"
            >
              <Play className="w-3 h-3 fill-current" />
              <span>{isExecuting ? 'Running...' : 'Execute Query'}</span>
            </button>
          </div>
        </div>

        <textarea
          value={sqlQuery}
          onChange={(e) => setSqlQuery(e.target.value)}
          rows={6}
          className="w-full p-4 font-mono text-xs bg-navy/95 text-ivory focus:outline-none resize-y leading-relaxed border-0"
          placeholder="Enter DuckDB SQL query..."
        />
      </div>

      {/* Error Banner */}
      {errorMessage && (
        <div className="p-4 bg-coral/10 border border-coral/30 rounded-xl text-coral text-xs flex items-center gap-2 animate-fade-in">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span className="font-mono">{errorMessage}</span>
        </div>
      )}

      {/* Query Results */}
      {queryResult && (
        <div className="card p-5 space-y-3 animate-fade-in">
          <div className="flex items-center justify-between pb-2 border-b border-beige">
            <div className="flex items-center gap-2">
              <Table className="w-4 h-4 text-forest" />
              <span className="text-sm font-semibold text-navy">Query Execution Results</span>
            </div>
            <div className="flex items-center gap-3 text-xs text-navy/50">
              <span>{queryResult.row_count} rows returned</span>
              <span>•</span>
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {queryResult.execution_time_ms} ms
              </span>
            </div>
          </div>

          <div className="overflow-x-auto border border-beige rounded-lg max-h-80">
            <table className="w-full text-left text-xs">
              <thead className="bg-beige/40 text-navy font-semibold sticky top-0 border-b border-beige">
                <tr>
                  {queryResult.columns.map((col) => (
                    <th key={col} className="p-2.5 whitespace-nowrap">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-beige/60">
                {queryResult.rows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-beige/10">
                    {row.map((val, cellIdx) => (
                      <td key={cellIdx} className="p-2.5 whitespace-nowrap text-navy/80">
                        {val !== null && val !== undefined ? String(val) : <span className="text-navy/30 italic">null</span>}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
