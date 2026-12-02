import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';

import { DashboardPage } from './pages/DashboardPage';
import { UploadPage } from './pages/UploadPage';
import { DocumentsPage } from './pages/DocumentsPage';
import { AnalysisPage } from './pages/AnalysisPage';
import { RedactionWorkspacePage } from './pages/RedactionWorkspacePage';
import { VerificationPage } from './pages/VerificationPage';
import { ReportsPage } from './pages/ReportsPage';
import { AuditPage } from './pages/AuditPage';
import { SettingsPage } from './pages/SettingsPage';
import { StorageManagerPage } from './pages/StorageManagerPage';

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Main Application - Direct Access without Login */}
        <Route element={<AppLayout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/documents" element={<DocumentsPage />} />
          <Route path="/documents/:id" element={<AnalysisPage />} />
          <Route path="/documents/:id/redact" element={<RedactionWorkspacePage />} />
          <Route path="/documents/:id/verification" element={<VerificationPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/history" element={<AuditPage />} />
          <Route path="/audit" element={<AuditPage />} />
          <Route path="/storage" element={<StorageManagerPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>

        {/* Fallback to Dashboard */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
