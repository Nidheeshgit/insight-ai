import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Dataset } from '../types';

interface DatasetStore {
  datasets: Dataset[];
  activeDataset: Dataset | null;
  isLoading: boolean;
  setDatasets: (datasets: Dataset[]) => void;
  addDataset: (dataset: Dataset) => void;
  removeDataset: (id: string) => void;
  setActiveDataset: (dataset: Dataset | null) => void;
  setIsLoading: (loading: boolean) => void;
}

export const useDatasetStore = create<DatasetStore>()(
  persist(
    (set) => ({
      datasets: [],
      activeDataset: null,
      isLoading: false,
      setDatasets: (datasets) =>
        set((state) => ({
          datasets,
          activeDataset:
            state.activeDataset && datasets.some((d) => d.dataset_id === state.activeDataset?.dataset_id)
              ? state.activeDataset
              : datasets[0] || null,
        })),
      addDataset: (dataset) =>
        set((s) => ({
          datasets: [dataset, ...s.datasets.filter((d) => d.dataset_id !== dataset.dataset_id)],
          activeDataset: dataset,
        })),
      removeDataset: (id) =>
        set((s) => {
          const filtered = s.datasets.filter((d) => d.dataset_id !== id);
          return {
            datasets: filtered,
            activeDataset: s.activeDataset?.dataset_id === id ? filtered[0] || null : s.activeDataset,
          };
        }),
      setActiveDataset: (dataset) => set({ activeDataset: dataset }),
      setIsLoading: (isLoading) => set({ isLoading }),
    }),
    { name: 'insight-ai-dataset-store' }
  )
);
