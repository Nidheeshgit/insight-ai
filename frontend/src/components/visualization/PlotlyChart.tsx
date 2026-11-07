import React, { useMemo } from 'react';
import Plot from 'react-plotly.js';
import type * as Plotly from 'plotly.js';

interface PlotlyChartProps {
  chartJson?: string;
  figureData?: { data: Plotly.Data[]; layout?: Partial<Plotly.Layout> };
  title?: string;
  className?: string;
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  chartJson,
  figureData,
  title,
  className = '',
}) => {
  const parsed = useMemo(() => {
    if (figureData) return figureData;
    if (!chartJson) return null;
    try {
      return JSON.parse(chartJson);
    } catch (e) {
      console.error('Failed to parse chart JSON:', e);
      return null;
    }
  }, [chartJson, figureData]);

  if (!parsed || !parsed.data) {
    return (
      <div className="flex items-center justify-center p-8 bg-beige/30 rounded-xl border border-beige text-navy/50 text-sm">
        No chart data available to render.
      </div>
    );
  }

  const mergedLayout: Partial<Plotly.Layout> = {
    ...parsed.layout,
    autosize: true,
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: {
      family: 'Inter, system-ui, sans-serif',
      color: '#17243A',
      size: 11,
      ...parsed.layout?.font,
    },
    margin: {
      l: 45,
      r: 25,
      t: title || parsed.layout?.title ? 50 : 30,
      b: 40,
      ...parsed.layout?.margin,
    },
    title: title
      ? { text: title, font: { size: 14, color: '#17243A' } }
      : parsed.layout?.title,
  };

  return (
    <div className={`w-full overflow-hidden bg-white/70 rounded-xl border border-beige/80 p-3 shadow-card ${className}`}>
      <Plot
        data={parsed.data}
        layout={mergedLayout}
        config={{
          responsive: true,
          displayModeBar: true,
          displaylogo: false,
          modeBarButtonsToRemove: ['lasso2d', 'select2d'],
        }}
        style={{ width: '100%', minHeight: '340px' }}
        useResizeHandler
      />
    </div>
  );
};
