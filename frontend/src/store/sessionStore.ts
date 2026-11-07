import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { v4 as uuidv4 } from 'uuid';
import type { ChatMessage } from '../types';

interface SessionStore {
  sessionId: string;
  messages: ChatMessage[];
  addMessage: (msg: ChatMessage) => void;
  updateLastMessage: (content: string, chart?: string, keyFindings?: string[]) => void;
  clearHistory: () => void;
  resetSession: () => void;
}

export const useSessionStore = create<SessionStore>()(
  persist(
    (set) => ({
      sessionId: uuidv4(),
      messages: [],
      addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),
      updateLastMessage: (content, chart, keyFindings) =>
        set((s) => {
          const msgs = [...s.messages];
          if (msgs.length > 0) {
            msgs[msgs.length - 1] = {
              ...msgs[msgs.length - 1],
              content,
              chart: chart !== undefined ? chart : msgs[msgs.length - 1].chart,
              key_findings: keyFindings !== undefined ? keyFindings : msgs[msgs.length - 1].key_findings,
              isStreaming: false,
            };
          }
          return { messages: msgs };
        }),
      clearHistory: () => set({ messages: [] }),
      resetSession: () => set({ sessionId: uuidv4(), messages: [] }),
    }),
    { name: 'insight-ai-session-store' }
  )
);
