import React, { useState, useEffect } from 'react';
import { useDatasetStore } from '../store/datasetStore';
import { visualizationApi } from '../services/api';
import { PlotlyChart } from '../components/visualization/PlotlyChart';
import {
  BarChart,
  BarChartHorizontal,
  LineChart,
  PieChart,
  ScatterChart,
  Activity,
  BoxSelect,
  Sparkles,
  Download,
  AlertCircle,
  Play,
} from 'lucide-react';
import type { ColumnGroups, ChartType } from '../types';

export const Visualizations: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();

  const [columnGroups, setColumnGroups] = useState<ColumnGroups>({
    numeric: [],
    categorical: [],
    datetime: [],
  });
  const [selectedChartType, setSelectedChartType] = useState<ChartType>('bar');
  const [xColumn, setXColumn] = useState<string>('');
  const [yColumn, setYColumn] = useState<string>('');
  const [chartTitle, setChartTitle] = useState<string>('');
  const [colorColumn, setColorColumn] = useState<string>('');

  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedChartJson, setGeneratedChartJson] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Fetch columns by type when dataset changes
  useEffect(() => {
    if (!activeDataset) return;

    visualizationApi
      .columns(activeDataset.dataset_id)
      .then((res) => {
        setColumnGroups(res.data);
        if (res.data.categorical.length > 0) {
          setXColumn(res.data.categorical[0]);
        } else if (res.data.numeric.length > 0) {
          setXColumn(res.data.numeric[0]);
        }
        if (res.data.numeric.length > 0) {
          setYColumn(res.data.numeric[0]);
        }
      })
      .catch((err) => {
        console.error('Failed to load columns:', err);
      });
  }, [activeDataset]);

  const chartTypesList: { id: ChartType; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'bar', label: 'Bar Chart', icon: BarChart },
    { id: 'hbar', label: 'Horizontal Bar', icon: BarChartHorizontal },
    { id: 'line', label: 'Line Chart', icon: LineChart },
    { id: 'pie', label: 'Pie Chart', icon: PieChart },
    { id: 'scatter', label: 'Scatter Plot', icon: ScatterChart },
    { id: 'histogram', label: 'Histogram', icon: Activity },
    { id: 'box', label: 'Box Plot', icon: BoxSelect },
  ];

  const handleGenerate = async () => {
    if (!activeDataset || !xColumn) return;

    setIsGenerating(true);
    setErrorMessage(null);

    try {
      const res = await visualizationApi.create({
        dataset_id: activeDataset.dataset_id,
        chart_type: selectedChartType,
        x_column: xColumn,
        y_column: yColumn || xColumn,
        title: chartTitle || undefined,
        color_column: colorColumn || undefined,
      });

      setGeneratedChartJson(res.data.chart_json);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to generate chart';
      setErrorMessage(msg);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="heading-lg text-navy">Visualizations Studio</h1>
        <p className="text-navy/60 text-sm mt-1">
          Craft publication-grade statistical charts powered by Plotly and Pandas.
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

          {/* Chart Type Selection */}
          <div className="space-y-2">
            <label className="text-label">Chart Type</label>
            <div className="grid grid-cols-2 gap-2">
              {chartTypesList.map((ct) => {
                const Icon = ct.icon;
                const isSelected = selectedChartType === ct.id;
                return (
                  <button
                    key={ct.id}
                    onClick={() => setSelectedChartType(ct.id)}
                    className={`p-2.5 rounded-lg border text-xs font-medium flex items-center gap-2 transition-all text-left ${
                      isSelected
                        ? 'border-coral bg-coral/10 text-coral font-semibold shadow-sm'
                        : 'border-beige bg-white text-navy/70 hover:bg-beige/30'
                    }`}
                  >
                    <Icon className="w-4 h-4 flex-shrink-0" />
                    <span className="truncate">{ct.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Axis Inputs */}
          <div className="space-y-3 pt-2 border-t border-beige">
            <div className="space-y-1">
              <label className="text-label">
                {selectedChartType === 'pie'
                  ? 'Slice Labels (Category)'
                  : selectedChartType === 'histogram'
                  ? 'Distribution Column'
                  : 'X-Axis Column'}
              </label>
              <select
                value={xColumn}
                onChange={(e) => setXColumn(e.target.value)}
                className="w-full select text-xs py-2"
              >
                {activeDataset?.column_names.map((col) => (
                  <option key={col} value={col}>
                    {col}
                  </option>
                ))}
              </select>
            </div>

            {selectedChartType !== 'histogram' && (
              <div className="space-y-1">
                <label className="text-label">
                  {selectedChartType === 'pie' ? 'Values (Numeric)' : 'Y-Axis Column (Numeric)'}
                </label>
                <select
                  value={yColumn}
                  onChange={(e) => setYColumn(e.target.value)}
                  className="w-full select text-xs py-2"
                >
                  {columnGroups.numeric.map((col) => (
                    <option key={col} value={col}>
                      {col} (numeric)
                    </option>
                  ))}
                </select>
              </div>
            )}

            <div className="space-y-1">
              <label className="text-label">Chart Title (Optional)</label>
              <input
                type="text"
                value={chartTitle}
                onChange={(e) => setChartTitle(e.target.value)}
                placeholder="e.g. Total Revenue by Region"
                className="w-full input text-xs py-2"
              />
            </div>
          </div>

          {/* Submit Button */}
          <button
            onClick={handleGenerate}
            disabled={isGenerating || !activeDataset || !xColumn}
            className="w-full btn-coral justify-center text-xs py-2.5 flex items-center gap-2 shadow-sm"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>{isGenerating ? 'Rendering Chart...' : 'Generate Visualization'}</span>
          </button>

          {errorMessage && (
            <div className="p-3 bg-coral/10 border border-coral/30 rounded-lg text-xs text-coral flex items-center gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}
        </div>

        {/* Right: Rendered Visualization Workspace */}
        <div className="lg:col-span-2 card p-6 flex flex-col justify-between">
          <div className="flex items-center justify-between pb-3 border-b border-beige">
            <span className="text-label">Interactive Preview</span>
            {generatedChartJson && (
              <span className="text-xs text-forest font-medium flex items-center gap-1">
                <Sparkles className="w-3.5 h-3.5" />
                Rendered with INSIGHT AI Palette
              </span>
            )}
          </div>

          <div className="my-auto py-6">
            {generatedChartJson ? (
              <PlotlyChart chartJson={generatedChartJson} title={chartTitle} />
            ) : (
              <div className="text-center py-20 text-navy/40 space-y-2">
                <BarChart className="w-12 h-12 mx-auto stroke-1 text-beige" />
                <p className="text-xs">
                  Configure your dimensions on the left and click Generate Visualization.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
