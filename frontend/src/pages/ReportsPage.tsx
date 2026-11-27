import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api, { downloadPrivacyReport } from '../services/api';
import { DocumentItem } from '../types';
import { FileText, Download, Eye, FileCheck2, AlertCircle } from 'lucide-react';
import { RiskBadge } from '../components/ui/RiskBadge';

export const ReportsPage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [downloadingDocId, setDownloadingDocId] = useState<string | null>(null);
  const [downloadError, setDownloadError] = useState<string>('');

  useEffect(() => {
    const fetchDocuments = async () => {
      try {
        const res = await api.get('/documents');
        setDocuments(res.data.documents.filter((d: DocumentItem) => d.status === 'analyzed' || d.status === 'redacted'));
      } catch (err) {
        console.error('Failed to load reports', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchDocuments();
  }, []);

  const handleDownloadReport = async (doc: DocumentItem) => {
    try {
      setDownloadingDocId(doc.id);
      setDownloadError('');
      await downloadPrivacyReport(doc.id, doc.original_filename);
    } catch (err) {
      setDownloadError(`Failed to download report for ${doc.original_filename}.`);
    } finally {
      setDownloadingDocId(null);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">
              Privacy & Compliance Reports
            </h1>
            <span className="px-2.5 py-1 rounded-full text-[11px] font-mono font-semibold bg-blue-50 text-blue-700 border border-blue-200">
              AUDIT CERTIFICATES
            </span>
          </div>
          <p className="text-xs sm:text-sm text-[#64748B] mt-1">
            Download certified compliance summaries, risk exposure assessments, and forensic verification certificates.
          </p>
        </div>
      </div>

      {downloadError && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex items-center gap-3 text-red-700 text-xs sm:text-sm">
          <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
          <span>{downloadError}</span>
        </div>
      )}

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
            <h3 className="text-sm font-semibold text-[#0F172A]">No reports generated yet</h3>
            <p className="text-xs text-[#64748B] mt-1 mb-4">Analyze a document to generate its official privacy report.</p>
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow-xs transition-colors"
            >
              Scan Document for Analysis
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {documents.map((doc) => {
              const isDownloading = downloadingDocId === doc.id;
              return (
                <div key={doc.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-slate-50/70 transition-colors">
                  <div className="flex items-center gap-4">
                    <div className="w-11 h-11 rounded-xl bg-blue-50 text-blue-600 border border-blue-100 flex items-center justify-center shrink-0">
                      <FileCheck2 className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2.5">
                        <h3 className="text-sm font-bold text-[#0F172A] tracking-tight">{doc.original_filename}</h3>
                        <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-slate-100 text-[#64748B] border border-[#E2E8F0]">
                          {doc.file_type}
                        </span>
                      </div>
                      <p className="text-xs text-[#64748B] mt-1 flex flex-wrap items-center gap-2">
                        <span>Analyzed on {new Date(doc.updated_at).toLocaleDateString()}</span>
                        <span>•</span>
                        <span>Status: <strong className="font-mono text-[#0F172A] uppercase">{doc.status}</strong></span>
                        {doc.total_entities !== undefined && (
                          <>
                            <span>•</span>
                            <span className="text-blue-700 font-mono font-semibold">{doc.total_entities} Findings</span>
                          </>
                        )}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 self-end sm:self-auto">
                    {doc.risk_level && <RiskBadge level={doc.risk_level} score={doc.risk_score} showScore />}
                    
                    <Link
                      to={`/documents/${doc.id}`}
                      className="p-2 bg-slate-100 hover:bg-slate-200 text-[#0F172A] rounded-xl text-xs transition-colors"
                      title="Inspect Findings"
                    >
                      <Eye className="w-4 h-4" />
                    </Link>

                    <button
                      onClick={() => handleDownloadReport(doc)}
                      disabled={isDownloading}
                      className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow-xs transition-colors disabled:opacity-50"
                    >
                      {isDownloading ? (
                        <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      ) : (
                        <Download className="w-3.5 h-3.5" />
                      )}
                      <span>{isDownloading ? 'Generating...' : 'Download PDF Report'}</span>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default ReportsPage;
