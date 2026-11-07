import React, { useState, useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { useDatasetStore } from '../../store/datasetStore';
import { datasetApi } from '../../services/api';

export const Layout: React.FC = () => {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const { setDatasets, setIsLoading } = useDatasetStore();

  useEffect(() => {
    // Initial fetch of datasets
    setIsLoading(true);
    datasetApi
      .list()
      .then((res) => {
        if (res.data) {
          setDatasets(res.data);
        }
      })
      .catch((err) => {
        console.error('Failed to fetch datasets:', err);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, [setDatasets, setIsLoading]);

  return (
    <div className="min-h-screen bg-ivory flex">
      {/* Sidebar */}
      <Sidebar isCollapsed={isCollapsed} onToggle={() => setIsCollapsed(!isCollapsed)} />

      {/* Main Content Area */}
      <div
        className={`flex-1 flex flex-col transition-all duration-300 min-w-0 ${
          isCollapsed ? 'ml-[72px]' : 'ml-[250px]'
        }`}
      >
        <Header />
        <main className="flex-1 p-6 sm:p-8 max-w-7xl w-full mx-auto animate-fade-in">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
