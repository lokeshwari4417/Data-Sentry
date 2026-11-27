import React, { useEffect, useState, useRef } from 'react';
import api, { 
  exportVaultBackup, 
  restoreVaultBackup, 
  clearTemporaryFiles, 
  resetVaultData 
} from '../services/api';
import { UserSettings } from '../types';
import { 
  Settings, 
  HardDrive, 
  Download, 
  Upload, 
  Trash2, 
  CheckCircle2, 
  AlertCircle, 
  AlertTriangle, 
  Sliders, 
  RefreshCw, 
  ShieldCheck,
  FileCheck2
} from 'lucide-react';

interface StorageBreakdown {
  total_size_bytes: number;
  total_size_mb: number;
  total_files: number;
  breakdown: {
    originals: { count: number; size_bytes: number };
    redacted: { count: number; size_bytes: number };
    reports: { count: number; size_bytes: number };
    temporary: { count: number; size_bytes: number };
    logs: { count: number; size_bytes: number };
    database: { count: number; size_bytes: number };
  };
}

export const SettingsPage: React.FC = () => {
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [storage, setStorage] = useState<StorageBreakdown | null>(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [isClearingTemp, setIsClearingTemp] = useState(false);
  const [isExportingBackup, setIsExportingBackup] = useState(false);
  const [isRestoringBackup, setIsRestoringBackup] = useState(false);
  const [showResetModal, setShowResetModal] = useState(false);
  const [resetConfirmationInput, setResetConfirmationInput] = useState('');
  const [isResettingVault, setIsResettingVault] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchData = async () => {
    try {
      const [settingsRes, storageRes] = await Promise.all([
        api.get('/settings'),
        api.get('/settings/storage'),
      ]);
      setSettings(settingsRes.data);
      setStorage(storageRes.data);
    } catch (err) {
      console.error('Failed to load settings or storage telemetry', err);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleSaveSettings = async (updates: Partial<UserSettings>) => {
    try {
      const res = await api.put('/settings', updates);
      setSettings(res.data);
      setMessage('Preferences saved successfully.');
      setTimeout(() => setMessage(''), 3000);
    } catch (err: any) {
      setError('Failed to update settings.');
      setTimeout(() => setError(''), 3000);
    }
  };

  const handleClearTemporary = async () => {
    setIsClearingTemp(true);
    setMessage('');
    setError('');
    try {
      const res = await clearTemporaryFiles();
      setMessage(`Successfully cleared ${res.deleted_files} temporary files (${res.cleared_mb} MB freed).`);
      await fetchData();
    } catch (err: any) {
      setError('Failed to clear temporary files.');
    } finally {
      setIsClearingTemp(false);
    }
  };

  const handleExportBackup = async () => {
    setIsExportingBackup(true);
    setMessage('');
    setError('');
    try {
      await exportVaultBackup();
      setMessage('Vault backup archive downloaded successfully.');
    } catch (err: any) {
      setError('Failed to export vault backup.');
    } finally {
      setIsExportingBackup(false);
    }
  };

  const handleRestoreFileSelected = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || !e.target.files[0]) return;
    const file = e.target.files[0];
    if (!file.name.endsWith('.zip')) {
      setError('Please select a valid .zip vault backup file.');
      return;
    }
    if (!window.confirm(`Restore vault from '${file.name}'? Existing documents and records will be updated.`)) {
      return;
    }

    setIsRestoringBackup(true);
    setMessage('');
    setError('');
    try {
      const res = await restoreVaultBackup(file);
      setMessage(res.message || 'Vault restored successfully.');
      await fetchData();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to restore vault backup.');
    } finally {
      setIsRestoringBackup(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleResetVault = async () => {
    if (resetConfirmationInput !== 'RESET') {
      setError('Please type RESET to confirm complete vault purge.');
      return;
    }
    setIsResettingVault(true);
    setError('');
    try {
      await resetVaultData();
      setShowResetModal(false);
      setResetConfirmationInput('');
      setMessage('Vault has been reset to pristine state.');
      await fetchData();
    } catch (err: any) {
      setError('Failed to reset vault.');
    } finally {
      setIsResettingVault(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs">
        <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">
          Vault Settings & Local Storage
        </h1>
        <p className="text-xs sm:text-sm text-[#64748B] mt-1">
          Configure on-device redaction defaults, inspect storage allocations, export encrypted backups, and manage temporary files.
        </p>
      </div>

      {message && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 flex items-center gap-3 text-emerald-800 text-xs sm:text-sm">
          <CheckCircle2 className="w-5 h-5 shrink-0 text-emerald-600" />
          <span>{message}</span>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex items-center gap-3 text-red-700 text-xs sm:text-sm">
          <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Redaction Preferences */}
      <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl space-y-5 shadow-xs">
        <div className="flex items-center gap-2 pb-3 border-b border-[#E2E8F0]">
          <Sliders className="w-5 h-5 text-blue-600" />
          <h2 className="text-base font-bold text-[#0F172A]">Redaction Preferences</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-[#0F172A] mb-1">
              Default Redaction Style
            </label>
            <select
              value={settings?.default_redaction_style || 'SOLID_BLACK'}
              onChange={(e) => handleSaveSettings({ default_redaction_style: e.target.value as any })}
              className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2 px-3 text-xs sm:text-sm text-[#0F172A] focus:outline-none focus:border-blue-500"
            >
              <option value="SOLID_BLACK">Solid Black Box (Permanent Cover)</option>
              <option value="TEXT_REDACTED">Token Replacement ([REDACTED])</option>
              <option value="CATEGORY_LABEL">Category Label ([AADHAAR_REDACTED], etc.)</option>
              <option value="CUSTOM_COLOR">Custom Solid Color</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-[#0F172A] mb-1">
              Default Custom Mask Color
            </label>
            <div className="flex items-center gap-2">
              <input
                type="color"
                value={settings?.custom_mask_color || '#000000'}
                onChange={(e) => handleSaveSettings({ custom_mask_color: e.target.value })}
                className="w-9 h-9 rounded border border-[#E2E8F0] bg-transparent cursor-pointer"
              />
              <span className="font-mono text-xs text-[#0F172A] uppercase">
                {settings?.custom_mask_color || '#000000'}
              </span>
            </div>
          </div>
        </div>

        <div className="space-y-3 pt-2">
          {/* Auto-verify */}
          <div className="flex items-center justify-between p-3.5 bg-slate-50 rounded-xl border border-[#E2E8F0]">
            <div>
              <span className="text-xs sm:text-sm font-semibold text-[#0F172A] block">
                Automatic Forensic Verification
              </span>
              <span className="text-xs text-[#64748B]">
                Automatically run 5-point leak verification check after every permanent redaction.
              </span>
            </div>
            <input
              type="checkbox"
              checked={settings?.auto_verify_after_redaction ?? true}
              onChange={(e) => handleSaveSettings({ auto_verify_after_redaction: e.target.checked })}
              className="w-4 h-4 text-blue-600 rounded focus:ring-0 cursor-pointer"
            />
          </div>

          {/* Mask Logs */}
          <div className="flex items-center justify-between p-3.5 bg-slate-50 rounded-xl border border-[#E2E8F0]">
            <div>
              <span className="text-xs sm:text-sm font-semibold text-[#0F172A] block">
                Mask Sensitive Strings in Audit Logs
              </span>
              <span className="text-xs text-[#64748B]">
                Prevent sensitive entity tokens from ever being saved in system execution logs.
              </span>
            </div>
            <input
              type="checkbox"
              checked={settings?.mask_logs ?? true}
              onChange={(e) => handleSaveSettings({ mask_logs: e.target.checked })}
              className="w-4 h-4 text-blue-600 rounded focus:ring-0 cursor-pointer"
            />
          </div>
        </div>
      </div>

      {/* Dedicated Local Storage Allocation */}
      <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl space-y-5 shadow-xs">
        <div className="flex items-center justify-between pb-3 border-b border-[#E2E8F0]">
          <div className="flex items-center gap-2">
            <HardDrive className="w-5 h-5 text-blue-600" />
            <h2 className="text-base font-bold text-[#0F172A]">Local Storage Allocation</h2>
          </div>
          <span className="text-xs font-semibold text-blue-600">
            {storage ? storage.total_size_mb.toFixed(1) : 0} MB Total
          </span>
        </div>

        <p className="text-xs sm:text-sm text-[#64748B]">
          All application files, database files, and processed documents are stored strictly inside your local folder:
          <code className="ml-1 text-xs bg-slate-100 text-[#0F172A] px-2 py-0.5 rounded font-mono">
            DataSentryData/
          </code>
        </p>

        {storage && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Original Documents</span>
              <span className="text-sm font-bold text-[#0F172A] font-mono mt-0.5 block">
                {(storage.breakdown.originals.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">{storage.breakdown.originals.count} files stored</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Redacted Outputs</span>
              <span className="text-sm font-bold text-emerald-700 font-mono mt-0.5 block">
                {(storage.breakdown.redacted.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">{storage.breakdown.redacted.count} protected files</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Audit Reports</span>
              <span className="text-sm font-bold text-[#0F172A] font-mono mt-0.5 block">
                {(storage.breakdown.reports.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">{storage.breakdown.reports.count} certificates</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Temporary Cache</span>
              <span className="text-sm font-bold text-[#64748B] font-mono mt-0.5 block">
                {(storage.breakdown.temporary.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">{storage.breakdown.temporary.count} temp files</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Local Database</span>
              <span className="text-sm font-bold text-[#0F172A] font-mono mt-0.5 block">
                {(storage.breakdown.database.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">SQLite storage</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 border border-[#E2E8F0]">
              <span className="text-[11px] text-[#64748B] block font-medium">Execution Logs</span>
              <span className="text-sm font-bold text-[#0F172A] font-mono mt-0.5 block">
                {(storage.breakdown.logs.size_bytes / (1024 * 1024)).toFixed(2)} MB
              </span>
              <span className="text-[10px] text-[#64748B]">{storage.breakdown.logs.count} log files</span>
            </div>
          </div>
        )}

        <div className="pt-2 flex flex-wrap items-center gap-3">
          <button
            onClick={handleClearTemporary}
            disabled={isClearingTemp}
            className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            {isClearingTemp ? (
              <div className="w-3.5 h-3.5 border-2 border-[#0F172A] border-t-transparent rounded-full animate-spin" />
            ) : (
              <RefreshCw className="w-4 h-4 text-blue-600" />
            )}
            <span>Clear Temporary Files</span>
          </button>
        </div>
      </div>

      {/* Backup and Restore */}
      <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl space-y-4 shadow-xs">
        <div className="flex items-center gap-2 pb-3 border-b border-[#E2E8F0]">
          <ShieldCheck className="w-5 h-5 text-blue-600" />
          <h2 className="text-base font-bold text-[#0F172A]">Vault Backup & Disaster Recovery</h2>
        </div>
        <p className="text-xs sm:text-sm text-[#64748B]">
          Export a complete portable ZIP snapshot of your DataSentry database and all encrypted document files, or restore an earlier backup.
        </p>

        <div className="flex flex-wrap items-center gap-3 pt-1">
          <button
            onClick={handleExportBackup}
            disabled={isExportingBackup}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            {isExportingBackup ? (
              <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Download className="w-4 h-4" />
            )}
            <span>Export Vault Backup (.zip)</span>
          </button>

          <input
            ref={fileInputRef}
            type="file"
            accept=".zip"
            onChange={handleRestoreFileSelected}
            className="hidden"
          />

          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isRestoringBackup}
            className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            {isRestoringBackup ? (
              <div className="w-3.5 h-3.5 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
            ) : (
              <Upload className="w-4 h-4 text-blue-600" />
            )}
            <span>Restore Backup from ZIP</span>
          </button>
        </div>
      </div>

      {/* Danger Zone: Reset All Vault Data */}
      <div className="bg-white border border-red-200 p-6 rounded-2xl space-y-4 shadow-xs">
        <div className="flex items-center gap-2 pb-3 border-b border-red-100">
          <Trash2 className="w-5 h-5 text-red-600" />
          <h2 className="text-base font-bold text-red-700">Danger Zone: Reset Vault</h2>
        </div>
        <p className="text-xs sm:text-sm text-[#64748B]">
          Permanently remove all documents, analysis records, redaction history, and generated reports from your local machine. This action cannot be reversed.
        </p>
        <button
          onClick={() => setShowResetModal(true)}
          className="px-4 py-2 bg-red-50 hover:bg-red-100 border border-red-200 text-red-700 rounded-xl text-xs sm:text-sm font-semibold transition-colors"
        >
          Reset All Vault Data
        </button>
      </div>

      {/* Reset Confirmation Modal */}
      {showResetModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white border border-red-200 rounded-2xl p-6 max-w-md w-full shadow-lg space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-xl bg-red-50 text-red-600 flex items-center justify-center shrink-0 border border-red-100">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-[#0F172A]">Purge All Vault Data?</h3>
                <p className="text-xs text-[#64748B] mt-1 leading-relaxed">
                  All documents in <code className="bg-slate-100 px-1 py-0.5 rounded text-[11px] font-mono">DataSentryData/</code> and database records will be erased.
                </p>
              </div>
            </div>

            <div className="space-y-2 text-xs">
              <label className="block text-[#0F172A] font-medium">
                Type <span className="font-bold font-mono text-red-600">RESET</span> to confirm:
              </label>
              <input
                type="text"
                value={resetConfirmationInput}
                onChange={(e) => setResetConfirmationInput(e.target.value)}
                placeholder="RESET"
                className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2 px-3 text-xs sm:text-sm text-[#0F172A] focus:outline-none focus:border-red-500 font-mono"
              />
            </div>

            <div className="flex justify-end gap-3 pt-2">
              <button
                type="button"
                disabled={isResettingVault}
                onClick={() => {
                  setShowResetModal(false);
                  setResetConfirmationInput('');
                }}
                className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={isResettingVault || resetConfirmationInput !== 'RESET'}
                onClick={handleResetVault}
                className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-xl text-xs sm:text-sm font-semibold transition-colors disabled:opacity-50"
              >
                {isResettingVault ? 'Purging Vault...' : 'Confirm Purge'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SettingsPage;
