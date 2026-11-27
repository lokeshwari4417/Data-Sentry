import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { 
  UploadCloud, 
  File, 
  AlertCircle, 
  Cpu, 
  Lock, 
  Fingerprint, 
  ArrowRight,
  ShieldCheck,
  Sparkles
} from 'lucide-react';

export const UploadPage: React.FC = () => {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [analysisStage, setAnalysisStage] = useState<string>('');
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  const ALLOWED_EXTS = ['.pdf', '.docx', '.png', '.jpg', '.jpeg', '.tiff', '.tif'];
  const MAX_SIZE_MB = 25;

  const validateAndSetFile = (selectedFile: File) => {
    setError('');
    const ext = '.' + selectedFile.name.split('.').pop()?.toLowerCase();
    if (!ALLOWED_EXTS.includes(ext)) {
      setError(`Unsupported file format. Please upload PDF, Word (DOCX), or standard images.`);
      return;
    }
    if (selectedFile.size > MAX_SIZE_MB * 1024 * 1024) {
      setError(`File size exceeds ${MAX_SIZE_MB}MB limit.`);
      return;
    }
    setFile(selectedFile);
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const handleUploadAndAnalyze = async () => {
    if (!file) return;
    setIsUploading(true);
    setError('');
    setUploadProgress(15);
    setAnalysisStage('Phase 1: Ingesting file & verifying MIME integrity...');

    const formData = new FormData();
    formData.append('file', file);

    try {
      // 1. Upload
      setUploadProgress(40);
      setAnalysisStage('Phase 2: Extracting text streams & performing OCR decomposition...');
      const uploadRes = await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      const documentId = uploadRes.data.id;

      // 2. Trigger automatic analysis pipeline
      setUploadProgress(75);
      setAnalysisStage('Phase 3: Running Presidio NLP, Verhoeff checksums & Indian PII scans...');
      await api.post(`/documents/${documentId}/analyze`);
      
      setUploadProgress(100);
      setAnalysisStage('Phase 4: Risk scoring complete. Navigating to findings...');

      // 3. Navigate to analysis results
      setTimeout(() => {
        navigate(`/documents/${documentId}`);
      }, 500);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload and process document.');
      setIsUploading(false);
      setUploadProgress(0);
      setAnalysisStage('');
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs">
        <div className="flex items-center gap-3">
          <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">
            Scan Document for Sensitive Data
          </h1>
          <span className="px-2.5 py-1 rounded-full text-[11px] font-mono font-semibold bg-blue-50 text-blue-700 border border-blue-200">
            LOCAL ENGINE
          </span>
        </div>
        <p className="text-xs sm:text-sm text-[#64748B] mt-1">
          Upload any PDF, Word document, or image to identify Aadhaar, PAN, financial numbers, and confidential strings before sharing.
        </p>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex items-center gap-3 text-red-700 text-xs sm:text-sm">
          <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Upload Dropzone */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-2xl p-10 sm:p-14 text-center cursor-pointer transition-all relative overflow-hidden bg-white shadow-xs ${
          dragActive
            ? 'border-blue-600 bg-blue-50/60 scale-[1.005]'
            : 'border-[#CBD5E1] hover:border-blue-400 hover:bg-slate-50/50'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.png,.jpg,.jpeg,.tiff,.tif"
          onChange={handleChange}
          className="hidden"
        />

        <div className="w-16 h-16 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center mx-auto mb-4 border border-blue-100">
          <UploadCloud className="w-8 h-8" />
        </div>

        <h3 className="text-base sm:text-lg font-bold text-[#0F172A] mb-1">
          Drag & Drop Document Here or <span className="text-blue-600 underline decoration-blue-300 hover:text-blue-700">Browse Files</span>
        </h3>
        <p className="text-xs sm:text-sm text-[#64748B] mb-6 max-w-md mx-auto">
          Fast on-device parsing. Supports PDF, Word documents (.docx), and high-resolution scanned images (.png, .jpg, .tiff)
        </p>

        {/* Supported Format Pills */}
        <div className="flex flex-wrap items-center justify-center gap-2 pt-4 border-t border-[#E2E8F0] max-w-lg mx-auto">
          {['PDF (.pdf)', 'Word (.docx)', 'Images (.png, .jpg, .tiff)'].map((fmt) => (
            <span
              key={fmt}
              className="px-3 py-1 bg-slate-100 rounded-lg text-xs font-mono font-medium text-[#0F172A]"
            >
              {fmt}
            </span>
          ))}
          <span className="px-3 py-1 text-xs font-mono text-[#64748B]">
            Max: {MAX_SIZE_MB}MB
          </span>
        </div>
      </div>

      {/* Selected File Details Banner */}
      {file && (
        <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xs">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0 border border-blue-100">
              <File className="w-6 h-6" />
            </div>
            <div>
              <p className="text-sm font-bold text-[#0F172A]">{file.name}</p>
              <p className="text-xs text-[#64748B] font-mono mt-0.5">
                {(file.size / (1024 * 1024)).toFixed(2)} MB • Format: {file.name.split('.').pop()?.toUpperCase()}
              </p>
            </div>
          </div>

          <button
            onClick={(e) => {
              e.stopPropagation();
              handleUploadAndAnalyze();
            }}
            disabled={isUploading}
            className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs sm:text-sm rounded-xl shadow-xs transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {isUploading ? (
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Cpu className="w-4 h-4" />
            )}
            <span>{isUploading ? 'Inspecting & Analyzing...' : 'Analyze Document Privacy'}</span>
            {!isUploading && <ArrowRight className="w-4 h-4" />}
          </button>
        </div>
      )}

      {/* Multi-Stage Upload & Analysis Progress */}
      {isUploading && (
        <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl space-y-3 shadow-xs">
          <div className="flex items-center justify-between text-xs sm:text-sm font-semibold text-[#0F172A]">
            <span className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-blue-600 animate-ping" />
              <span>{analysisStage}</span>
            </span>
            <span className="font-mono text-blue-600">{uploadProgress}%</span>
          </div>

          <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
            <div
              className="bg-blue-600 h-full transition-all duration-300 rounded-full"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>

          <div className="flex items-center justify-between text-[11px] text-[#64748B] font-mono pt-1">
            <span>Deterministic checks active</span>
            <span>100% on-device processing</span>
          </div>
        </div>
      )}

      {/* Security Architecture Guarantees */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
        <div className="bg-white border border-[#E2E8F0] p-4 rounded-xl flex items-start gap-3 shadow-2xs">
          <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
            <Lock className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-[#0F172A]">Local Processing</h4>
            <p className="text-[11px] text-[#64748B] mt-0.5">Documents never transit to third-party generative AI models.</p>
          </div>
        </div>
        <div className="bg-white border border-[#E2E8F0] p-4 rounded-xl flex items-start gap-3 shadow-2xs">
          <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0">
            <Fingerprint className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-[#0F172A]">Indian PII Recognizers</h4>
            <p className="text-[11px] text-[#64748B] mt-0.5">Verhoeff Aadhaar checks, PAN status & RBI IFSC validation.</p>
          </div>
        </div>
        <div className="bg-white border border-[#E2E8F0] p-4 rounded-xl flex items-start gap-3 shadow-2xs">
          <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-[#0F172A]">Permanent Redaction</h4>
            <p className="text-[11px] text-[#64748B] mt-0.5">Irreversible glyph eradication verified with 5-point forensic check.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;
