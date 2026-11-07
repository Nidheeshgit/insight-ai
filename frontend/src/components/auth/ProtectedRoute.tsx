import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Sparkles } from 'lucide-react';

export const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="min-h-screen bg-ivory flex flex-col items-center justify-center space-y-4">
        <div className="w-12 h-12 rounded-xl bg-coral flex items-center justify-center text-white font-bold shadow-lg shadow-coral/30 animate-pulse">
          <Sparkles className="w-6 h-6" />
        </div>
        <div className="text-xs font-semibold text-navy/60 tracking-wider uppercase animate-pulse">
          Verifying security credentials...
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
};
