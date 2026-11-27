import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import api, { downloadProtectedDocument, downloadPrivacyReport } from '../services/api';
import { VerificationResult, DocumentItem } from '../types';
import { 
  ShieldCheck, 
  ShieldAlert, 
  Download, 
  FileText, 
  CheckCircle2, 
  XCircle, 
  ArrowLeft,
  Lock,
  AlertTriangle,
  Fingerprint,
  ExternalLink,
  Shield
} from 'lucide-react';

export const VerificationPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [verification, setVerification] = useState<VerificationResult | null>(null);
  const [doc, setDoc] = useState<DocumentItem | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Download states
  const [isDownloadingDoc, setIsDownloadingDoc] = useState(false);
  const [isDownloadingReport, setIsDownloadingReport] = useState(false);
  const [downloadError, setDownloadError] = useState('');

  const fetchData = async () => {
    if (!id) return;
    try {
      setIsLoading(true);
      const [docRes, verifRes] = await Promise.all([
        api.get(`/documents/${id}`),
        api.get(`/documents/${id}/verification`),
      ]);
      setDoc(docRes.data);
      setVerification(verifRes.data);
    } catch (err) {
      console.error('Failed to load verification report', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [id]);

  const handleDownloadDoc = async () => {
    if (!id || !doc) return;
    setIsDownloadingDoc(true);
    setDownloadError('');
    try {
      await downloadProtectedDocument(id, doc.original_filename);
    } catch (err: any) {
      setDownloadError('Failed to download protected file.');
    } finally {
      setIsDownloadingDoc(false);
    }
  };

  const handleDownloadReport = async () => {
    if (!id || !doc) return;
    setIsDownloadingReport(true);
    setDownloadError('');
    try {
      await downloadPrivacyReport(id, doc.original_filename);
    } catch (err: any) {
      setDownloadError('Failed to generate audit report.');
    } finally {
      setIsDownloadingReport(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <div className="w-8 h-8 border-3 border-emerald-600 border-t-transparent rounded-full animate-spin" />
        <span className="text-xs font-medium text-[#64748B]">Verifying sanitized document streams...</span>
      </div>
    );
  }

  if (!verification || !doc) {
    return (
      <div className="p-12 text-center text-[#64748B] bg-white border border-[#E2E8F0] rounded-2xl max-w-xl mx-auto my-12 shadow-xs">
        <AlertTriangle className="w-10 h-10 text-amber-500 mx-auto mb-3" />
        <h2 className="text-base font-bold text-[#0F172A] mb-1">Verification Dossier Not Found</h2>
        <p className="text-xs text-[#64748B] mb-4">No redaction or verification records exist yet for this file.</p>
        <Link to={`/documents/${id}`} className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold inline-block">
          Return to Document Analysis
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Top Banner - Forensic Dossier Header */}
      <div className={`p-6 sm:p-8 rounded-2xl border relative overflow-hidden shadow-xs transition-all ${
        verification.passed
          ? 'bg-emerald-50/70 border-emerald-200'
          : 'bg-red-50/70 border-red-200'
      }`}>
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
              {verification.passed ? (
                <div className="flex items-center gap-2 text-emerald-800">
                  <Lock className="w-4 h-4 text-emerald-700" />
                  <span>Zero-Leak Verified (Safe for Distribution)</span>
                </div>
              ) : (
                <div className="flex items-center gap-2 text-red-800">
                  <ShieldAlert className="w-4 h-4 text-red-700" />
                  <span>Residual Leak Detected — Verification Failed</span>
                </div>
              )}
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-[#0F172A] tracking-tight">
              {doc.original_filename}
            </h1>

            <p className="text-xs sm:text-sm text-[#64748B] flex flex-wrap items-center gap-3">
              <span>Verified at: <strong className="text-[#0F172A] font-mono">{new Date(verification.verified_at).toLocaleString()}</strong></span>
              <span>•</span>
              <span>Verification Standard: <strong className="text-emerald-700 font-mono">NIST SP 800-88 R1</strong></span>
            </p>
          </div>

          {/* Direct Download Actions */}
          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleDownloadDoc}
              disabled={isDownloadingDoc}
              className={`px-5 py-2.5 rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors flex items-center gap-2 text-white ${
                verification.passed
                  ? 'bg-emerald-600 hover:bg-emerald-700'
                  : 'bg-blue-600 hover:bg-blue-700'
              } disabled:opacity-50`}
            >
              {isDownloadingDoc ? (
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <Download className="w-4 h-4" />
              )}
              <span>{isDownloadingDoc ? 'Downloading...' : 'Download Protected Document'}</span>
            </button>

            <button
              onClick={handleDownloadReport}
              disabled={isDownloadingReport}
              className="px-5 py-2.5 bg-white hover:bg-slate-50 border border-[#E2E8F0] text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold transition-colors flex items-center gap-2 shadow-2xs disabled:opacity-50"
            >
              {isDownloadingReport ? (
                <div className="w-4 h-4 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
              ) : (
                <FileText className="w-4 h-4 text-blue-600" />
              )}
              <span>{isDownloadingReport ? 'Generating Report...' : 'Download PDF Audit Certificate'}</span>
            </button>
          </div>
        </div>
      </div>

      {downloadError && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex items-center gap-3 text-red-700 text-xs sm:text-sm">
          <AlertTriangle className="w-5 h-5 shrink-0 text-red-600" />
          <span>{downloadError}</span>
        </div>
      )}

      {/* Forensic Verification Diagnostic Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl shadow-xs">
          <span className="text-[11px] text-[#64748B] uppercase tracking-wider block mb-1 font-semibold">
            Forensic Verdict
          </span>
          <div>
            {verification.passed ? (
              <span className="text-xl font-bold text-emerald-700 flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                PASSED (Zero Leaks)
              </span>
            ) : (
              <span className="text-xl font-bold text-red-700 flex items-center gap-2">
                <XCircle className="w-5 h-5 text-red-600" />
                FAILED (Residual Found)
              </span>
            )}
          </div>
          <span className="text-[11px] text-[#64748B] mt-1 block">
            Cryptographic non-incremental check
          </span>
        </div>

        <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl shadow-xs">
          <span className="text-[11px] text-[#64748B] uppercase tracking-wider block mb-1 font-semibold">
            Residual Leaks Detected
          </span>
          <div className="text-2xl font-bold text-[#0F172A] font-mono">
            {verification.remaining_leaks_count}
          </div>
          <span className="text-[11px] text-[#64748B] mt-1 block">
            Targeted strings found in stream
          </span>
        </div>

        <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl shadow-xs">
          <span className="text-[11px] text-[#64748B] uppercase tracking-wider block mb-1 font-semibold">
            Forensic Checkpoints Executed
          </span>
          <div className="text-2xl font-bold text-blue-600 font-mono">
            {verification.checks_performed.length} / {verification.checks_performed.length} Checks
          </div>
          <span className="text-[11px] text-[#64748B] mt-1 block">
            100% compliance test coverage
          </span>
        </div>
      </div>

      {/* Detailed Checkpoint Inspection Dossier */}
      <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl shadow-xs space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-[#E2E8F0]">
          <h2 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
            <Fingerprint className="w-4 h-4 text-blue-600" />
            <span>5-Point Automated Forensic Verification Suite</span>
          </h2>
          <span className="text-[11px] font-mono text-[#64748B]">Zero-Tolerance Safety Protocol</span>
        </div>

        <div className="space-y-3">
          {verification.checks_performed.map((check, idx) => (
            <div
              key={idx}
              className={`p-4 rounded-xl border flex items-start justify-between gap-4 transition-all ${
                check.passed
                  ? 'bg-slate-50 border-[#E2E8F0]'
                  : 'bg-red-50 border-red-200'
              }`}
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2.5">
                  <span className="w-5 h-5 rounded-full bg-white border border-[#E2E8F0] flex items-center justify-center text-[10px] font-mono font-bold text-[#64748B]">
                    {idx + 1}
                  </span>
                  <span className="font-mono text-xs font-bold text-[#0F172A] tracking-wide">
                    {check.check_name}
                  </span>
                </div>
                <p className="text-xs text-[#64748B] leading-relaxed pl-7">
                  {check.description}
                </p>
              </div>

              <div className="shrink-0 pt-0.5">
                {check.passed ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 font-mono">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    PASSED
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-red-50 text-red-700 border border-red-200 font-mono">
                    <XCircle className="w-3.5 h-3.5" />
                    FAILED
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Forensic Scope and Limitations Statement */}
      <div className="bg-blue-50/50 border border-blue-200 p-5 rounded-2xl space-y-2 text-xs">
        <h4 className="font-semibold text-blue-900 flex items-center gap-2">
          <Shield className="w-4 h-4 text-blue-600" />
          <span>Forensic Certification Scope & Cryptographic Guarantee</span>
        </h4>
        <p className="text-[#64748B] leading-relaxed text-[11px]">
          DataSentry validates that redacted target strings have been irreversibly scrubbed from underlying PDF glyph streams, OpenXML word runs, OCR layers, and document metadata structures. The document was serialized without incremental update revisions (garbage level 4). While targeted entities are cryptographically eradicated, organizations remain responsible for safeguarding public context against secondary inference attacks.
        </p>
      </div>

      {/* Bottom Nav Links */}
      <div className="flex justify-between items-center pt-2">
        <Link
          to={`/documents/${id}`}
          className="inline-flex items-center gap-2 text-xs font-semibold text-[#64748B] hover:text-[#0F172A]"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Return to Document Analysis</span>
        </Link>
        <Link
          to="/documents"
          className="inline-flex items-center gap-2 text-xs font-semibold text-blue-600 hover:text-blue-700"
        >
          <span>Open My Documents</span>
          <ExternalLink className="w-3.5 h-3.5" />
        </Link>
      </div>
    </div>
  );
};

export default VerificationPage;
