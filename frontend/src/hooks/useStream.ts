import { useState, useCallback } from 'react';
import { getApiBaseUrl } from '../services/api';

export function useStream() {
  const [isStreaming, setIsStreaming] = useState(false);

  const streamAnalysis = useCallback(
    async (
      request: { dataset_id: string; question: string; session_id: string },
      callbacks: {
        onChunk: (text: string) => void;
        onChart: (chartJson: string) => void;
        onDone: () => void;
        onError: (err: string) => void;
      }
    ) => {
      setIsStreaming(true);
      const baseUrl = getApiBaseUrl();

      try {
        const response = await fetch(`${baseUrl}/api/analyze/stream`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(request),
        });

        if (!response.ok) {
          const errorText = await response.text();
          throw new Error(`HTTP ${response.status}: ${errorText}`);
        }

        const reader = response.body?.getReader();
        if (!reader) {
          throw new Error('Streaming response body is unavailable.');
        }

        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            const trimmed = line.trim();
            if (!trimmed.startsWith('data: ')) continue;
            const dataStr = trimmed.slice(6).trim();

            if (dataStr === '[DONE]') {
              callbacks.onDone();
              setIsStreaming(false);
              return;
            }

            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.text) callbacks.onChunk(parsed.text);
              if (parsed.chart) callbacks.onChart(parsed.chart);
              if (parsed.error) callbacks.onError(parsed.error);
            } catch {
              // Ignore non-json chunk parse errors
            }
          }
        }

        callbacks.onDone();
      } catch (err: unknown) {
        const errMsg = err instanceof Error ? err.message : 'Analysis streaming encountered an error';
        callbacks.onError(errMsg);
      } finally {
        setIsStreaming(false);
      }
    },
    []
  );

  return { streamAnalysis, isStreaming };
}
