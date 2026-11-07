import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { PublicOnlyRoute } from './components/auth/PublicOnlyRoute';

import { Layout } from './components/layout/Layout';
import { Dashboard } from './pages/Dashboard';
import { Upload } from './pages/Upload';
import { Datasets } from './pages/Datasets';
import { AIAnalyst } from './pages/AIAnalyst';
import { Visualizations } from './pages/Visualizations';
import { DataQuality } from './pages/DataQuality';
import { AnomalyDetection } from './pages/AnomalyDetection';
import { SQLWorkspace } from './pages/SQLWorkspace';
import { History } from './pages/History';
import { Settings } from './pages/Settings';

// Auth Pages
import { Login } from './pages/Login';
import { Signup } from './pages/Signup';
import { VerifyOTP } from './pages/VerifyOTP';
import { ForgotPassword } from './pages/ForgotPassword';

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public Auth Routes */}
          <Route
            path="/login"
            element={
              <PublicOnlyRoute>
                <Login />
              </PublicOnlyRoute>
            }
          />
          <Route
            path="/signup"
            element={
              <PublicOnlyRoute>
                <Signup />
              </PublicOnlyRoute>
            }
          />
          <Route path="/verify-otp" element={<VerifyOTP />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />

          {/* Protected Application Routes */}
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="upload" element={<Upload />} />
            <Route path="datasets" element={<Datasets />} />
            <Route path="analyst" element={<AIAnalyst />} />
            <Route path="visualizations" element={<Visualizations />} />
            <Route path="quality" element={<DataQuality />} />
            <Route path="anomaly" element={<AnomalyDetection />} />
            <Route path="sql" element={<SQLWorkspace />} />
            <Route path="history" element={<History />} />
            <Route path="settings" element={<Settings />} />
          </Route>

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
