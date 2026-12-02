import React, { useState, useEffect, useMemo } from 'react';
import { 
  HardDrive, 
  Trash2, 
  Copy, 
  Sparkles, 
  ShieldCheck, 
  AlertTriangle, 
  RefreshCw, 
  CheckCircle2, 
  FileText, 
  Search, 
  Filter, 
  Info,
  Clock,
  Layers,
  CheckSquare,
  Square,
  X
} from 'lucide-react';
import api from '../services/api';
import { StorageScanResponse, StorageItem, CleanupResponse } from '../types';

export const StorageManagerPage: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(true);
  const [cleaning, setCleaning] = useState<boolean>(false);
  const [scanData, setScanData] = useState<StorageScanResponse | null>(null);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [categoryFilter, setCategoryFilter] = useState<string>('ALL');
  const [showConfirmModal, setShowConfirmModal] = useState<boolean>(false);
  const [cleanupResult, setCleanupResult] = useState<CleanupResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const fetchScan = async () => {
    try {
      setLoading(true);
      setErrorMsg(null);
      const res = await api.get<StorageScanResponse>('/storage/scan');
      setScanData(res.data);
      // Auto-select safe items by default or keep previous selection
      setSelectedIds(new Set());
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'Failed to scan storage.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchScan();
  }, []);

  // Filtered preview items
  const filteredItems = useMemo(() => {
    if (!scanData?.items) return [];
    return scanData.items.filter((item) => {
      const matchesSearch = 
        item.filename.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.reason.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.sha256.toLowerCase().includes(searchQuery.toLowerCase());

      const matchesCat = 
        categoryFilter === 'ALL' ||
        item.category === categoryFilter ||
        (categoryFilter === 'SAFE' && item.is_safe_to_delete);

      return matchesSearch && matchesCat;
    });
  }, [scanData, searchQuery, categoryFilter]);

  // Bulk Selection Handlers
  const handleSelectAllDuplicates = () => {
    if (!scanData) return;
    const next = new Set(selectedIds);
    scanData.items.forEach((item) => {
      if (item.category === 'DUPLICATE') {
        next.add(item.id);
      }
    });
    setSelectedIds(next);
  };

  const handleSelectAllDummy = () => {
    if (!scanData) return;
    const next = new Set(selectedIds);
    scanData.items.forEach((item) => {
      if (item.category === 'DUMMY_SAMPLE') {
        next.add(item.id);
      }
    });
    setSelectedIds(next);
  };

  const handleSelectAllSafe = () => {
    if (!scanData) return;
    const next = new Set<string>();
    scanData.items.forEach((item) => {
      if (item.is_safe_to_delete) {
        next.add(item.id);
      }
    });
    setSelectedIds(next);
  };

  const handleDeselectAll = () => {
    setSelectedIds(new Set());
  };

  const toggleSelect = (id: string) => {
    const next = new Set(selectedIds);
    if (next.has(id)) {
      next.delete(id);
    } else {
      next.add(id);
    }
    setSelectedIds(next);
  };

  // Selected space calculation
  const selectedSpaceFormatted = useMemo(() => {
    if (!scanData) return '0 B';
    const totalBytes = scanData.items
      .filter((i) => selectedIds.has(i.id))
      .reduce((sum, i) => sum + i.file_size, 0);

    if (totalBytes < 1024) return `${totalBytes} B`;
    if (totalBytes < 1024 * 1024) return `${(totalBytes / 1024).toFixed(1)} KB`;
    return `${(totalBytes / (1024 * 1024)).toFixed(2)} MB`;
  }, [scanData, selectedIds]);

  // Execute Cleanup
  const handleExecuteCleanup = async () => {
    try {
      setCleaning(true);
      setErrorMsg(null);
      const res = await api.post<CleanupResponse>('/storage/cleanup', {
        document_ids: Array.from(selectedIds),
        clear_temporary: true,
        remove_orphaned: true
      });
      setCleanupResult(res.data);
      setShowConfirmModal(false);
      // Refresh scan data
      await fetchScan();
    } catch (err: any) {
      setErrorMsg(err.response?.data?.detail || 'Failed to execute storage cleanup.');
    } finally {
      setCleaning(false);
    }
  };

  return (
    <div className="space-y-6 pb-12 max-w-7xl mx-auto">
      {/* Header Banner */}
      <div className="bg-white rounded-2xl border border-[#E2E8F0] p-6 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-600 text-xs font-semibold uppercase tracking-wider">
              Local Vault Optimization
            </span>
          </div>
          <h1 className="text-2xl font-bold text-[#0F172A] tracking-tight flex items-center gap-2.5">
            <HardDrive className="w-7 h-7 text-blue-600" />
            Storage Manager
          </h1>
          <p className="text-sm text-[#64748B] mt-1">
            Audit stored documents, identify duplicate SHA-256 files, clean up dummy samples, and reclaim disk space.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={fetchScan}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-[#0F172A] bg-white border border-[#CBD5E1] rounded-xl hover:bg-[#F8FAFC] transition-colors shadow-2xs disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 text-blue-600 ${loading ? 'animate-spin' : ''}`} />
            Refresh Storage
          </button>
          <button
            onClick={() => setShowConfirmModal(true)}
            disabled={selectedIds.size === 0 || loading || cleaning}
            className="flex items-center gap-2 px-5 py-2.5 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 rounded-xl transition-all shadow-sm shadow-blue-500/20 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Trash2 className="w-4 h-4" />
            Remove Selected ({selectedIds.size})
          </button>
        </div>
      </div>

      {/* Completion Summary Alert */}
      {cleanupResult && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-5 shadow-sm relative">
          <button
            onClick={() => setCleanupResult(null)}
            className="absolute top-4 right-4 p-1 text-emerald-600 hover:text-emerald-800 rounded-lg hover:bg-emerald-100"
          >
            <X className="w-5 h-5" />
          </button>
          <div className="flex items-start gap-3.5">
            <div className="w-10 h-10 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0 shadow-sm">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <h3 className="text-base font-bold text-emerald-950">
                Storage Cleanup Completed Successfully
              </h3>
              <p className="text-sm text-emerald-800 mt-1">
                Successfully recovered <strong className="font-semibold text-emerald-950">{cleanupResult.storage_recovered_formatted}</strong> of storage across {cleanupResult.total_removed} files.
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-3 pt-3 border-t border-emerald-200/60 text-xs text-emerald-900">
                <div>
                  <span className="text-emerald-700 block">Duplicates Removed</span>
                  <span className="font-bold text-sm text-emerald-950">{cleanupResult.duplicates_removed}</span>
                </div>
                <div>
                  <span className="text-emerald-700 block">Dummy Files Removed</span>
                  <span className="font-bold text-sm text-emerald-950">{cleanupResult.dummy_removed}</span>
                </div>
                <div>
                  <span className="text-emerald-700 block">Vault Remaining</span>
                  <span className="font-bold text-sm text-emerald-950">{cleanupResult.remaining_documents} docs ({cleanupResult.remaining_storage_formatted})</span>
                </div>
                <div>
                  <span className="text-emerald-700 block">Status</span>
                  <span className="font-bold text-sm text-emerald-600">Vault Organized</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Error message */}
      {errorMsg && (
        <div className="bg-rose-50 border border-rose-200 rounded-2xl p-4 text-sm text-rose-800 flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3.5">
        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Total Docs</span>
            <FileText className="w-4 h-4 text-slate-500" />
          </div>
          <div className="text-xl font-bold text-[#0F172A]">
            {loading ? '...' : scanData?.total_documents ?? 0}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">Vault entries</p>
        </div>

        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Genuine Docs</span>
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-xl font-bold text-emerald-600">
            {loading ? '...' : scanData?.genuine_documents ?? 0}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">Protected user files</p>
        </div>

        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Duplicates</span>
            <Copy className="w-4 h-4 text-amber-500" />
          </div>
          <div className="text-xl font-bold text-amber-600">
            {loading ? '...' : scanData?.duplicate_documents ?? 0}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">Identical SHA-256</p>
        </div>

        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Dummy/Samples</span>
            <Sparkles className="w-4 h-4 text-purple-500" />
          </div>
          <div className="text-xl font-bold text-purple-600">
            {loading ? '...' : scanData?.dummy_documents ?? 0}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">Test & synthetic files</p>
        </div>

        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Temp Files</span>
            <Clock className="w-4 h-4 text-slate-400" />
          </div>
          <div className="text-xl font-bold text-[#0F172A]">
            {loading ? '...' : scanData?.temporary_files ?? 0}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">Extraction cache</p>
        </div>

        <div className="bg-white rounded-xl border border-[#E2E8F0] p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-[#64748B] mb-1">
            <span>Total Storage</span>
            <HardDrive className="w-4 h-4 text-blue-600" />
          </div>
          <div className="text-xl font-bold text-blue-600">
            {loading ? '...' : scanData?.total_storage_formatted ?? '0 MB'}
          </div>
          <p className="text-[11px] text-[#64748B] mt-1">On local disk</p>
        </div>

        <div className="bg-white rounded-xl border border-emerald-200 bg-emerald-50/30 p-4 shadow-2xs">
          <div className="flex items-center justify-between text-xs font-medium text-emerald-800 mb-1">
            <span>Recoverable</span>
            <Trash2 className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-xl font-bold text-emerald-700">
            {loading ? '...' : scanData?.recoverable_formatted ?? '0 KB'}
          </div>
          <p className="text-[11px] text-emerald-600 mt-1">Space reclaimable</p>
        </div>
      </div>

      {/* Action Controls & Quick Filters */}
      <div className="bg-white rounded-2xl border border-[#E2E8F0] p-5 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
          {/* Quick Select Actions */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold text-[#64748B] uppercase tracking-wider mr-1">
              Select:
            </span>
            <button
              onClick={handleSelectAllDuplicates}
              className="px-3 py-1.5 text-xs font-semibold text-amber-700 bg-amber-50 hover:bg-amber-100 border border-amber-200 rounded-lg transition-colors flex items-center gap-1.5"
            >
              <Copy className="w-3.5 h-3.5" />
              All Duplicates
            </button>
            <button
              onClick={handleSelectAllDummy}
              className="px-3 py-1.5 text-xs font-semibold text-purple-700 bg-purple-50 hover:bg-purple-100 border border-purple-200 rounded-lg transition-colors flex items-center gap-1.5"
            >
              <Sparkles className="w-3.5 h-3.5" />
              All Dummy Files
            </button>
            <button
              onClick={handleSelectAllSafe}
              className="px-3 py-1.5 text-xs font-semibold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 rounded-lg transition-colors flex items-center gap-1.5"
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              All Safe Items
            </button>
            {selectedIds.size > 0 && (
              <button
                onClick={handleDeselectAll}
                className="px-3 py-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors"
              >
                Deselect All
              </button>
            )}
          </div>

          {/* Selected items indicator */}
          <div className="text-xs font-medium text-[#64748B] flex items-center gap-2 bg-[#F8FAFC] px-3 py-2 rounded-xl border border-[#E2E8F0]">
            <span className="w-2 h-2 rounded-full bg-blue-600 animate-pulse"></span>
            <span>
              <strong>{selectedIds.size}</strong> file{selectedIds.size === 1 ? '' : 's'} selected ({selectedSpaceFormatted})
            </span>
          </div>
        </div>

        {/* Search & Filter Bar */}
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 pt-3 border-t border-[#E2E8F0]">
          <div className="relative flex-1 max-w-md">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search by filename, reason, or SHA-256..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-9 pr-4 py-2 text-sm bg-white border border-[#CBD5E1] rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600"
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-400 shrink-0" />
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              className="text-xs font-medium text-[#0F172A] bg-white border border-[#CBD5E1] rounded-xl px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600"
            >
              <option value="ALL">All Categories</option>
              <option value="SAFE">Safe to Delete Only</option>
              <option value="DUPLICATE">Duplicates Only</option>
              <option value="DUMMY_SAMPLE">Dummy / Samples Only</option>
              <option value="GENUINE">Genuine User Files</option>
              <option value="TEMPORARY">Temporary Cache</option>
              <option value="ORPHANED">Orphaned Files</option>
            </select>
          </div>
        </div>
      </div>

      {/* Cleanup Preview Table */}
      <div className="bg-white rounded-2xl border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-[#E2E8F0] flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-[#0F172A] flex items-center gap-2">
              <Layers className="w-5 h-5 text-blue-600" />
              Vault Files & Cleanup Preview
            </h2>
            <p className="text-xs text-[#64748B] mt-0.5">
              Review every file, its SHA-256 checksum, classification rationale, and safety status.
            </p>
          </div>
          <div className="text-xs text-[#64748B]">
            Showing <strong>{filteredItems.length}</strong> of {scanData?.items.length ?? 0} files
          </div>
        </div>

        {loading ? (
          <div className="p-16 text-center">
            <RefreshCw className="w-8 h-8 text-blue-600 animate-spin mx-auto mb-3" />
            <p className="text-sm font-semibold text-[#0F172A]">Scanning Local Vault Storage...</p>
            <p className="text-xs text-[#64748B] mt-1">Calculating SHA-256 hashes and clustering duplicates</p>
          </div>
        ) : filteredItems.length === 0 ? (
          <div className="p-16 text-center">
            <ShieldCheck className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
            <p className="text-sm font-bold text-[#0F172A]">No Matching Files Found</p>
            <p className="text-xs text-[#64748B] mt-1">Your vault is clean or matches the applied filters.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="bg-[#F8FAFC] border-b border-[#E2E8F0] text-xs font-semibold text-[#64748B] uppercase tracking-wider">
                  <th className="py-3 px-4 w-12 text-center">
                    <span className="sr-only">Select</span>
                  </th>
                  <th className="py-3 px-4">Document / File</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Size</th>
                  <th className="py-3 px-4">Detection Reason</th>
                  <th className="py-3 px-4">Safety Status</th>
                  <th className="py-3 px-4">SHA-256 Hash</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0]">
                {filteredItems.map((item) => {
                  const isSelected = selectedIds.has(item.id);
                  return (
                    <tr 
                      key={item.id}
                      onClick={() => toggleSelect(item.id)}
                      className={`hover:bg-[#F8FAFC] cursor-pointer transition-colors ${
                        isSelected ? 'bg-blue-50/50' : ''
                      }`}
                    >
                      <td className="py-3 px-4 text-center" onClick={(e) => e.stopPropagation()}>
                        <button
                          type="button"
                          onClick={() => toggleSelect(item.id)}
                          className="text-[#64748B] hover:text-blue-600"
                        >
                          {isSelected ? (
                            <CheckSquare className="w-4 h-4 text-blue-600" />
                          ) : (
                            <Square className="w-4 h-4 text-slate-300" />
                          )}
                        </button>
                      </td>

                      {/* Filename & Type */}
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-2.5">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-bold tracking-wider ${
                            item.file_type === 'PDF' ? 'bg-rose-50 text-rose-600 border border-rose-200' :
                            item.file_type === 'DOCX' ? 'bg-blue-50 text-blue-600 border border-blue-200' :
                            item.file_type === 'PNG' || item.file_type === 'JPG' ? 'bg-emerald-50 text-emerald-600 border border-emerald-200' :
                            'bg-slate-100 text-slate-600'
                          }`}>
                            {item.file_type}
                          </span>
                          <div className="truncate max-w-xs font-semibold text-[#0F172A]" title={item.filename}>
                            {item.filename}
                          </div>
                        </div>
                        <p className="text-[11px] text-[#64748B] mt-0.5">
                          Uploaded: {item.upload_date}
                        </p>
                      </td>

                      {/* Category Badge */}
                      <td className="py-3 px-4">
                        {item.category === 'GENUINE' && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                            <ShieldCheck className="w-3.5 h-3.5" />
                            Genuine
                          </span>
                        )}
                        {item.category === 'DUPLICATE' && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                            <Copy className="w-3.5 h-3.5" />
                            Duplicate Copy
                          </span>
                        )}
                        {item.category === 'DUMMY_SAMPLE' && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-purple-50 text-purple-700 border border-purple-200">
                            <Sparkles className="w-3.5 h-3.5" />
                            Dummy Sample
                          </span>
                        )}
                        {item.category === 'TEMPORARY' && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200">
                            <Clock className="w-3.5 h-3.5" />
                            Temporary Cache
                          </span>
                        )}
                        {item.category === 'ORPHANED' && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                            <AlertTriangle className="w-3.5 h-3.5" />
                            Orphaned File
                          </span>
                        )}
                      </td>

                      {/* File Size */}
                      <td className="py-3 px-4 font-mono text-xs text-[#0F172A]">
                        {item.file_size_formatted}
                      </td>

                      {/* Detection Reason */}
                      <td className="py-3 px-4 max-w-xs text-xs text-[#64748B]">
                        <p className="line-clamp-2" title={item.reason}>
                          {item.reason}
                        </p>
                        {item.duplicate_of_name && (
                          <p className="text-[11px] text-amber-600 mt-0.5">
                            Original: <strong>{item.duplicate_of_name}</strong>
                          </p>
                        )}
                      </td>

                      {/* Safety Status */}
                      <td className="py-3 px-4">
                        {item.is_safe_to_delete ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-semibold bg-emerald-100/70 text-emerald-800">
                            <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                            Safe to Delete
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-semibold bg-slate-100 text-slate-700">
                            <ShieldCheck className="w-3 h-3 text-blue-600" />
                            Original (Keep)
                          </span>
                        )}
                      </td>

                      {/* SHA-256 Hash snippet */}
                      <td className="py-3 px-4 font-mono text-[11px] text-[#64748B]" title={item.sha256}>
                        {item.sha256.substring(0, 12)}...
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Confirmation Modal */}
      {showConfirmModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl border border-[#E2E8F0] shadow-xl max-w-md w-full p-6 animate-in fade-in zoom-in-95">
            <div className="w-12 h-12 rounded-xl bg-rose-50 text-rose-600 flex items-center justify-center mb-4">
              <AlertTriangle className="w-6 h-6" />
            </div>
            
            <h3 className="text-lg font-bold text-[#0F172A]">
              Confirm Permanent Deletion
            </h3>
            
            <p className="text-sm text-[#64748B] mt-2">
              You are about to permanently delete <strong className="text-[#0F172A]">{selectedIds.size} file{selectedIds.size === 1 ? '' : 's'}</strong> and recover <strong className="text-emerald-600">{selectedSpaceFormatted}</strong> from your Local Vault.
            </p>

            <div className="mt-4 p-3 bg-[#F8FAFC] rounded-xl border border-[#E2E8F0] text-xs text-[#64748B] space-y-1">
              <div className="flex justify-between">
                <span>Selected Items:</span>
                <span className="font-semibold text-[#0F172A]">{selectedIds.size}</span>
              </div>
              <div className="flex justify-between">
                <span>Estimated Reclaimed Storage:</span>
                <span className="font-semibold text-emerald-600">{selectedSpaceFormatted}</span>
              </div>
              <div className="flex justify-between">
                <span>Original Documents Retained:</span>
                <span className="font-semibold text-blue-600">{scanData?.genuine_documents ?? 0}</span>
              </div>
            </div>

            <p className="text-[11px] text-rose-600 mt-3 font-medium">
              * Note: Physical files and associated database records will be permanently removed.
            </p>

            <div className="flex items-center justify-end gap-3 mt-6">
              <button
                type="button"
                onClick={() => setShowConfirmModal(false)}
                disabled={cleaning}
                className="px-4 py-2 text-sm font-semibold text-[#0F172A] bg-white border border-[#CBD5E1] rounded-xl hover:bg-[#F8FAFC] transition-colors"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleExecuteCleanup}
                disabled={cleaning}
                className="flex items-center gap-2 px-5 py-2 text-sm font-semibold text-white bg-rose-600 hover:bg-rose-700 rounded-xl transition-all shadow-sm shadow-rose-500/20 disabled:opacity-50"
              >
                {cleaning ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    Cleaning...
                  </>
                ) : (
                  <>
                    <Trash2 className="w-4 h-4" />
                    Confirm & Delete
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StorageManagerPage;
