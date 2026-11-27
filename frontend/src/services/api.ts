import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Download helper for protected documents (binary blob)
export const downloadProtectedDocument = async (documentId: string, filename: string) => {
  const res = await api.get(`/documents/${documentId}/download`, { responseType: 'blob' });
  const blob = new Blob([res.data]);
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `protected_${filename}`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
};

// Download helper for original documents (binary blob)
export const downloadOriginalDocument = async (documentId: string, filename: string) => {
  const res = await api.get(`/documents/${documentId}/original`, { responseType: 'blob' });
  const blob = new Blob([res.data]);
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
};

// Download helper for official privacy audit report
export const downloadPrivacyReport = async (documentId: string, filename: string) => {
  const res = await api.get(`/documents/${documentId}/report`, { responseType: 'blob' });
  const blob = new Blob([res.data], { type: 'application/pdf' });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${filename}_PrivacyReport.pdf`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
};

// Backup export helper: downloads zip file of DataSentryData
export const exportVaultBackup = async () => {
  const res = await api.get('/settings/backup', { responseType: 'blob' });
  const blob = new Blob([res.data], { type: 'application/zip' });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
  a.download = `datasentry_vault_backup_${timestamp}.zip`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
};

// Backup restore helper: uploads zip file to restore DataSentryData
export const restoreVaultBackup = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  const res = await api.post('/settings/restore', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
};

// Clear temporary files
export const clearTemporaryFiles = async () => {
  const res = await api.post('/settings/clear-temp');
  return res.data;
};

// Reset all vault data
export const resetVaultData = async () => {
  const res = await api.post('/settings/reset');
  return res.data;
};

export default api;
