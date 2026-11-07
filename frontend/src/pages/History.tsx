import React, { useState, useEffect } from 'react';
import { analysisApi } from '../services/api';
import { useSessionStore } from '../store/sessionStore';
import { useDatasetStore } from '../store/datasetStore';
import { PlotlyChart } from '../components/visualization/PlotlyChart';
import {
  History as HistoryIcon,
  Clock,
  Database,
  Sparkles,
  Bot,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import type { HistoryItem } from '../types';

export const History: React.FC = () => {
  const { sessionId } = useSessionStore();
  const { datasets } = useDatasetStore();
  const [historyItems, setHistoryItems] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    setIsLoading(true);
    analysisApi
      .history()
      .then((res) => {
        setHistoryItems(res.data);
      })
      .catch((err) => {
        console.error('Failed to load history:', err);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, [sessionId]);

  const toggleExpand = (id: string) => {
    setExpandedId((prev) => (prev === id ? null : id));
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      {/* Header */}
      <div>
        <h1 className="heading-lg text-navy">Analysis Record & History</h1>
        <p className="text-navy/60 text-sm mt-1">
          Review past natural language analyses, agentic reasoning traces, and generated visual artifacts.
        </p>
      </div>

      {isLoading && (
        <div className="p-12 text-center text-navy/50 text-sm">
          Loading historical records from SQLite...
        </div>
      )}

      {!isLoading && historyItems.length === 0 && (
        <div className="card p-12 text-center text-navy/50 space-y-3">
          <HistoryIcon className="w-10 h-10 text-beige mx-auto stroke-1" />
          <h3 className="font-semibold text-navy text-sm">No analysis history found</h3>
          <p className="text-xs text-navy/50 max-w-xs mx-auto">
            Interact with your datasets using the AI Analyst to establish an audit trail of decisions.
          </p>
        </div>
      )}

      <div className="space-y-4">
        {historyItems.map((item) => {
          const isExpanded = expandedId === item.analysis_id;
          const ds = datasets.find((d) => d.dataset_id === item.dataset_id);

          return (
            <div
              key={item.analysis_id}
              className="card overflow-hidden hover:border-navy/30 transition-all"
            >
              <div
                onClick={() => toggleExpand(item.analysis_id)}
                className="p-4 cursor-pointer flex items-center justify-between gap-4 bg-white hover:bg-beige/10 transition-colors"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-8 h-8 rounded-lg bg-coral/10 text-coral flex items-center justify-center flex-shrink-0">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="min-w-0">
                    <div className="font-semibold text-sm text-navy truncate">
                      {item.question}
                    </div>
                    <div className="text-[11px] text-navy/40 flex items-center gap-3 mt-0.5">
                      <span className="flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {new Date(item.timestamp).toLocaleString()}
                      </span>
                      {ds && (
                        <span className="flex items-center gap-1">
                          <Database className="w-3 h-3" />
                          {ds.filename}
                        </span>
                      )}
                      <span className="capitalize badge-navy text-[10px]">
                        {item.analysis_type}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-navy/40">
                  {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                </div>
              </div>

              {isExpanded && (
                <div className="p-5 border-t border-beige bg-ivory/30 space-y-4 animate-fade-in text-xs leading-relaxed text-navy">
                  <div className="whitespace-pre-wrap font-sans text-sm">{item.answer}</div>

                  {item.chart && (
                    <div className="pt-2">
                      <PlotlyChart chartJson={item.chart} />
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
