import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api, { downloadProtectedDocument } from '../services/api';
import { DocumentItem } from '../types';
import { RiskBadge } from '../components/ui/RiskBadge';
import { 
  FileText, 
  Trash2, 
  Eye, 
  Search, 
  ShieldCheck, 
  Download, 
  UploadCloud,
  RefreshCw,
  EyeOff
} from 'lucide-react';

export const DocumentsPage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [search, setSearch] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [downloadingDocId, setDownloadingDocId] = useState<string | null>(null);

  const fetchDocuments = async () => {
    try {
      setIsLoading(true);
      const res = await api.get('/documents', {
        params: { search: search || undefined },
      });
      setDocuments(res.data.documents);
    } catch (err) {
      console.error('Failed to fetch documents', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [search]);

  const handleDelete = async (id: string, name: string) => {
    if (!window.confirm(`Permanently delete '${name}' and its associated privacy analysis records?`)) {
      return;
    }
    try {
      await api.delete(`/documents/${id}`);
      setDocuments(documents.filter((d) => d.id !== id));
    } catch (err) {
      alert('Failed to delete document.');
    }
  };

  const handleDownload = async (doc: DocumentItem) => {
    try {
      setDownloadingDocId(doc.id);
      await downloadProtectedDocument(doc.id, doc.original_filename);
    } catch (err) {
      alert('Failed to download document.');
    } finally {
      setDownloadingDocId(null);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">My Documents</h1>
          <p className="text-xs sm:text-sm text-[#64748B] mt-1">Manage, analyze, and retrieve permanently redacted files</p>
        </div>
        <Link
          to="/upload"
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 active:bg-blue-800 text-white rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors self-start sm:self-auto"
        >
          <UploadCloud className="w-4 h-4" />
          <span>Scan Document</span>
        </Link>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex items-center gap-3 bg-white border border-[#E2E8F0] p-3 rounded-2xl shadow-xs">
        <div className="relative flex-1">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search documents by filename..."
            className="w-full bg-slate-50 border border-[#E2E8F0] focus:border-blue-500 focus:outline-none rounded-xl py-2 pl-10 pr-4 text-xs sm:text-sm text-[#0F172A] placeholder-[#94A3B8]"
          />
          <Search className="w-4 h-4 text-[#94A3B8] absolute left-3.5 top-2.5 sm:top-3" />
        </div>
        <button
          onClick={fetchDocuments}
          title="Refresh"
          className="p-2 text-[#64748B] hover:text-[#0F172A] bg-slate-50 border border-[#E2E8F0] rounded-xl hover:bg-slate-100 transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Documents Table */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl overflow-hidden shadow-xs">
        {isLoading ? (
          <div className="flex items-center justify-center p-12">
            <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : documents.length === 0 ? (
          <div className="p-12 text-center">
            <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center mx-auto mb-3">
              <FileText className="w-6 h-6" />
            </div>
            <h3 className="text-sm font-semibold text-[#0F172A]">No documents found</h3>
            <p className="text-xs text-[#64748B] mt-1 mb-4">Upload a PDF or document to begin privacy analysis.</p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow-xs transition-colors"
            >
              <UploadCloud className="w-4 h-4" />
              <span>Scan Document</span>
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs sm:text-sm">
              <thead>
                <tr className="border-b border-[#E2E8F0] bg-slate-50 text-[#64748B] uppercase tracking-wider text-[11px] font-semibold">
                  <th className="py-3 px-5">Document Name</th>
                  <th className="py-3 px-5">Format</th>
                  <th className="py-3 px-5">Status</th>
                  <th className="py-3 px-5">Risk Level</th>
                  <th className="py-3 px-5">Findings</th>
                  <th className="py-3 px-5">Uploaded</th>
                  <th className="py-3 px-5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-[#0F172A]">
                {documents.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50/70 transition-colors">
                    <td className="py-3.5 px-5 font-medium text-[#0F172A] flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center shrink-0 border border-blue-100">
                        <FileText className="w-4 h-4" />
                      </div>
                      <span className="truncate max-w-xs font-semibold">{d.original_filename}</span>
                    </td>
                    <td className="py-3.5 px-5 font-mono uppercase text-[#64748B] text-xs">{d.file_type}</td>
                    <td className="py-3.5 px-5">
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-semibold uppercase ${
                        d.status === 'redacted'
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : d.status === 'analyzed'
                          ? 'bg-blue-50 text-blue-700 border border-blue-200'
                          : 'bg-amber-50 text-amber-700 border border-amber-200'
                      }`}>
                        <span className={`w-1.5 h-1.5 rounded-full ${
                          d.status === 'redacted' ? 'bg-emerald-600' :
                          d.status === 'analyzed' ? 'bg-blue-600' : 'bg-amber-600'
                        }`} />
                        <span>{d.status}</span>
                      </span>
                    </td>
                    <td className="py-3.5 px-5">
                      {d.risk_level ? (
                        <RiskBadge level={d.risk_level} score={d.risk_score} showScore />
                      ) : (
                        <span className="text-[#94A3B8]">—</span>
                      )}
                    </td>
                    <td className="py-3.5 px-5 font-mono text-xs">
                      {d.total_entities !== undefined ? (
                        <span className="text-blue-700 font-semibold">{d.total_entities} items</span>
                      ) : (
                        <span className="text-[#94A3B8]">—</span>
                      )}
                    </td>
                    <td className="py-3.5 px-5 text-[#64748B] text-xs">
                      {new Date(d.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3.5 px-5 text-right">
                      <div className="inline-flex items-center gap-1.5">
                        <Link
                          to={`/documents/${d.id}`}
                          title="View Analysis"
                          className="p-1.5 rounded-lg bg-slate-100 hover:bg-blue-50 text-[#64748B] hover:text-blue-600 transition-colors"
                        >
                          <Eye className="w-4 h-4" />
                        </Link>

                        <Link
                          to={`/documents/${d.id}/redact`}
                          title="Redaction Studio"
                          className="p-1.5 rounded-lg bg-slate-100 hover:bg-blue-50 text-[#64748B] hover:text-blue-600 transition-colors"
                        >
                          <EyeOff className="w-4 h-4" />
                        </Link>

                        {d.status === 'redacted' && (
                          <>
                            <Link
                              to={`/documents/${d.id}/verification`}
                              title="Forensic Verification Dossier"
                              className="p-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 transition-colors"
                            >
                              <ShieldCheck className="w-4 h-4" />
                            </Link>
                            <button
                              onClick={() => handleDownload(d)}
                              disabled={downloadingDocId === d.id}
                              title="Download Protected Document"
                              className="p-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 transition-colors disabled:opacity-50"
                            >
                              {downloadingDocId === d.id ? (
                                <div className="w-4 h-4 border-2 border-emerald-600 border-t-transparent rounded-full animate-spin" />
                              ) : (
                                <Download className="w-4 h-4" />
                              )}
                            </button>
                          </>
                        )}

                        <button
                          onClick={() => handleDelete(d.id, d.original_filename)}
                          title="Delete Document"
                          className="p-1.5 rounded-lg hover:bg-red-50 text-[#64748B] hover:text-red-600 transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default DocumentsPage;
