import React, { useState, useRef, useEffect } from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { useSessionStore } from '../store/sessionStore';
import { useStream } from '../hooks/useStream';
import { PlotlyChart } from '../components/visualization/PlotlyChart';
import {
  Bot,
  Send,
  Sparkles,
  Database,
  RefreshCw,
  Table,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  ArrowRight,
  TrendingUp,
} from 'lucide-react';
import { v4 as uuidv4 } from 'uuid';
import type { ChatMessage } from '../types';

export const AIAnalyst: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();
  const { sessionId, messages, addMessage, updateLastMessage, clearHistory } = useSessionStore();
  const { streamAnalysis, isStreaming } = useStream();

  const [inputQuestion, setInputQuestion] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const suggestedQuestions = [
    'Give me an overview of this dataset.',
    'Find the top-performing categories.',
    'Identify trends over time.',
    'Detect unusual values in numeric columns.',
    'Explain data-quality problems.',
    'Which category has the highest value?',
    'Show me monthly or category distributions.',
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isStreaming]);

  const handleSend = async (questionToSend?: string) => {
    const question = (questionToSend || inputQuestion).trim();
    if (!question || isStreaming || !activeDataset) return;

    setInputQuestion('');

    // Add user message
    const userMsg: ChatMessage = {
      id: uuidv4(),
      role: 'user',
      content: question,
      timestamp: new Date(),
    };
    addMessage(userMsg);

    // Add placeholder assistant message
    const assistantId = uuidv4();
    const assistantMsg: ChatMessage = {
      id: assistantId,
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      isStreaming: true,
    };
    addMessage(assistantMsg);

    let accumulatedText = '';
    let accumulatedChart: string | undefined = undefined;

    await streamAnalysis(
      {
        dataset_id: activeDataset.dataset_id,
        question,
        session_id: sessionId,
      },
      {
        onChunk: (textChunk) => {
          accumulatedText += textChunk;
          updateLastMessage(accumulatedText, accumulatedChart);
        },
        onChart: (chartJson) => {
          accumulatedChart = chartJson;
          updateLastMessage(accumulatedText, accumulatedChart);
        },
        onDone: () => {
          updateLastMessage(accumulatedText, accumulatedChart);
        },
        onError: (err) => {
          accumulatedText = accumulatedText
            ? `${accumulatedText}\n\n⚠️ Error during analysis: ${err}`
            : `⚠️ Unable to complete analysis: ${err}`;
          updateLastMessage(accumulatedText, accumulatedChart);
        },
      }
    );
  };

  return (
    <div className="flex flex-col lg:flex-row gap-6 h-[calc(100vh-140px)] min-h-[600px]">
      {/* Left: Dataset Context Panel (25-30% width) */}
      <div className="w-full lg:w-80 flex-shrink-0 flex flex-col gap-4">
        {/* Dataset Card */}
        <div className="card p-4 space-y-3">
          <div className="flex items-center justify-between pb-2 border-b border-beige">
            <span className="text-label">Active Context</span>
            <div className="badge-navy text-[10px]">Groq Agentic</div>
          </div>

          {datasets.length === 0 ? (
            <div className="text-xs text-navy/50 py-4 text-center">
              No datasets loaded. Upload a file to start analyzing.
            </div>
          ) : (
            <>
              <div>
                <select
                  value={activeDataset?.dataset_id || ''}
                  onChange={(e) => {
                    const ds = datasets.find((d) => d.dataset_id === e.target.value);
                    if (ds) setActiveDataset(ds);
                  }}
                  className="w-full select text-xs py-2 font-semibold text-navy bg-beige/30"
                >
                  {datasets.map((d) => (
                    <option key={d.dataset_id} value={d.dataset_id}>
                      {d.filename}
                    </option>
                  ))}
                </select>
              </div>

              {activeDataset && (
                <div className="space-y-2 pt-1 text-xs">
                  <div className="flex justify-between py-1 border-b border-beige/60">
                    <span className="text-navy/50">Rows</span>
                    <span className="font-semibold text-navy">
                      {activeDataset.rows.toLocaleString()}
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-beige/60">
                    <span className="text-navy/50">Columns</span>
                    <span className="font-semibold text-navy">{activeDataset.columns}</span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-beige/60">
                    <span className="text-navy/50">Quality Score</span>
                    <span className="font-semibold text-forest">
                      {activeDataset.quality_score}%
                    </span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-navy/50">Duplicates</span>
                    <span className="font-semibold text-navy">
                      {activeDataset.duplicate_rows}
                    </span>
                  </div>
                </div>
              )}
            </>
          )}
        </div>

        {/* Dataset Columns Overview */}
        {activeDataset && (
          <div className="card p-4 flex-1 flex flex-col min-h-0">
            <span className="text-label mb-2">Column Schema</span>
            <div className="flex-1 overflow-y-auto space-y-1.5 pr-1 text-xs">
              {activeDataset.column_names.map((col) => (
                <div
                  key={col}
                  className="p-1.5 bg-beige/20 rounded flex items-center justify-between text-navy/80 hover:bg-beige/40 transition-colors"
                >
                  <span className="truncate max-w-[130px] font-medium">{col}</span>
                  <span className="text-[10px] text-navy/40 uppercase font-mono">
                    {activeDataset.column_types?.[col] || 'text'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Right: Main Conversation Workspace (70-75% width) */}
      <div className="flex-1 card flex flex-col overflow-hidden bg-white shadow-card">
        {/* Chat Header */}
        <div className="p-3.5 px-5 border-b border-beige flex items-center justify-between bg-beige/10">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-coral/10 text-coral flex items-center justify-center font-bold">
              <Bot className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs font-bold text-navy flex items-center gap-1.5">
                <span>INSIGHT AI Analyst</span>
                <span className="w-1.5 h-1.5 rounded-full bg-forest"></span>
              </div>
              <div className="text-[10px] text-navy/50">
                Llama 3.3 70B • Tool-augmented statistical execution
              </div>
            </div>
          </div>

          <button
            onClick={clearHistory}
            className="text-xs text-navy/40 hover:text-coral transition-colors flex items-center gap-1"
            title="Clear Chat History"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Reset</span>
          </button>
        </div>

        {/* Chat Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto p-5 space-y-6">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto space-y-6 py-8">
              <div className="w-14 h-14 rounded-2xl bg-coral/10 text-coral flex items-center justify-center">
                <Sparkles className="w-7 h-7" />
              </div>
              <div className="space-y-1">
                <h3 className="font-bold text-navy text-base">
                  What would you like to understand?
                </h3>
                <p className="text-xs text-navy/60">
                  Ask quantitative questions in natural language. Calculations will be computed with Pandas and DuckDB, not guessed.
                </p>
              </div>

              {/* Suggested Questions Grid */}
              <div className="w-full space-y-2 text-left">
                <span className="text-label text-center block">Suggested Questions</span>
                <div className="flex flex-col gap-1.5">
                  {suggestedQuestions.map((q, i) => (
                    <button
                      key={i}
                      onClick={() => handleSend(q)}
                      disabled={!activeDataset}
                      className="text-xs text-navy/80 hover:text-navy hover:bg-beige/40 border border-beige/60 p-2.5 rounded-lg text-left transition-all flex items-center justify-between group disabled:opacity-50"
                    >
                      <span>{q}</span>
                      <ArrowRight className="w-3.5 h-3.5 text-coral opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0 ml-2" />
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            messages.map((msg) => {
              const isUser = msg.role === 'user';
              return (
                <div
                  key={msg.id}
                  className={`flex gap-3 animate-fade-in ${
                    isUser ? 'justify-end' : 'justify-start'
                  }`}
                >
                  {!isUser && (
                    <div className="w-8 h-8 rounded-lg bg-navy text-ivory flex items-center justify-center flex-shrink-0 mt-0.5">
                      <Bot className="w-4 h-4 text-coral" />
                    </div>
                  )}

                  <div
                    className={`max-w-[85%] rounded-xl p-4 text-sm leading-relaxed ${
                      isUser
                        ? 'bg-navy text-ivory font-medium rounded-tr-none shadow-sm'
                        : 'bg-ivory/60 border border-beige text-navy rounded-tl-none shadow-sm space-y-3'
                    }`}
                  >
                    {/* Assistant / User Text */}
                    <div className="whitespace-pre-wrap font-sans">
                      {msg.content || (
                        <div className="flex items-center gap-2 text-navy/40 text-xs italic">
                          <span className="animate-spin text-coral">⚙️</span>
                          <span>Consulting DuckDB and analytical tools...</span>
                        </div>
                      )}
                    </div>

                    {/* Render Chart if available */}
                    {msg.chart && (
                      <div className="pt-2">
                        <PlotlyChart chartJson={msg.chart} />
                      </div>
                    )}
                  </div>
                </div>
              );
            })
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Bar */}
        <div className="p-3 border-t border-beige bg-beige/10">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              value={inputQuestion}
              onChange={(e) => setInputQuestion(e.target.value)}
              placeholder={
                activeDataset
                  ? `Ask a question about ${activeDataset.filename}...`
                  : 'Please upload a dataset first'
              }
              disabled={isStreaming || !activeDataset}
              className="flex-1 input text-sm bg-white"
            />
            <button
              type="submit"
              disabled={isStreaming || !inputQuestion.trim() || !activeDataset}
              className="btn-coral px-4 py-2 flex items-center gap-1.5 shadow-sm"
            >
              <span>{isStreaming ? 'Analyzing...' : 'Ask'}</span>
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
