import React, { useEffect, useState, useMemo } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import api from '../services/api';
import { DocumentAnalysis, DetectedEntity, DocumentItem } from '../types';
import { RiskBadge } from '../components/ui/RiskBadge';
import { CategoryBadge } from '../components/ui/CategoryBadge';
import { 
  ShieldAlert, 
  ShieldCheck, 
  EyeOff, 
  FileText, 
  Layers, 
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Plus,
  X,
  AlertTriangle,
  Search,
  Sparkles
} from 'lucide-react';

export const AnalysisPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [analysis, setAnalysis] = useState<DocumentAnalysis | null>(null);
  const [doc, setDoc] = useState<DocumentItem | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [selectedSeverity, setSelectedSeverity] = useState<string>('ALL');
  const [activePage, setActivePage] = useState<number>(1);
  const [selectedEntityId, setSelectedEntityId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Custom entity modal state
  const [showAddCustomModal, setShowAddCustomModal] = useState(false);
  const [customText, setCustomText] = useState('');
  const [customCategory, setCustomCategory] = useState<'Personal' | 'Financial' | 'Confidential' | 'Other'>('Confidential');
  const [customSeverity, setCustomSeverity] = useState<'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'>('HIGH');
  const [isSubmittingCustom, setIsSubmittingCustom] = useState(false);
  const [customError, setCustomError] = useState('');

  const navigate = useNavigate();

  const fetchData = async () => {
    if (!id) return;
    try {
      const [docRes, analysisRes] = await Promise.all([
        api.get(`/documents/${id}`),
        api.get(`/documents/${id}/analysis`),
      ]);
      setDoc(docRes.data);
      setAnalysis(analysisRes.data);
    } catch (err) {
      console.error('Failed to load analysis', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [id]);

  // Compute category counts
  const categoryCounts = useMemo(() => {
    if (!analysis) return { ALL: 0, Personal: 0, Financial: 0, Confidential: 0, Other: 0 };
    const counts = { ALL: analysis.entities.length, Personal: 0, Financial: 0, Confidential: 0, Other: 0 };
    analysis.entities.forEach((ent) => {
      if (ent.category in counts) {
        counts[ent.category as keyof typeof counts]++;
      } else {
        counts.Other++;
      }
    });
    return counts;
  }, [analysis]);

  // Filter entities
  const filteredEntities = useMemo(() => {
    if (!analysis) return [];
    return analysis.entities.filter((ent) => {
      const matchesCat = selectedCategory === 'ALL' || ent.category === selectedCategory;
      const matchesSev = selectedSeverity === 'ALL' || ent.severity === selectedSeverity;
      return matchesCat && matchesSev;
    });
  }, [analysis, selectedCategory, selectedSeverity]);

  // Handle adding custom entity
  const handleAddCustomEntity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!customText.trim() || !id) return;
    setIsSubmittingCustom(true);
    setCustomError('');

    try {
      await api.post(`/documents/${id}/custom-entity`, {
        text: customText.trim(),
        category: customCategory,
        entity_type: 'CUSTOM_OPERATOR_DESIGNATED',
        page_number: activePage,
        severity: customSeverity,
      });
      setCustomText('');
      setShowAddCustomModal(false);
      // Refresh analysis to reflect updated risk score and entities
      await fetchData();
    } catch (err: any) {
      setCustomError(err.response?.data?.detail || 'Failed to add custom sensitive rule.');
    } finally {
      setIsSubmittingCustom(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin" />
        <span className="text-xs font-medium text-[#64748B]">Loading privacy risk analysis...</span>
      </div>
    );
  }

  if (!analysis || !doc) {
    return (
      <div className="p-12 text-center text-[#64748B] bg-white border border-[#E2E8F0] rounded-2xl max-w-xl mx-auto my-12 shadow-xs">
        <AlertTriangle className="w-10 h-10 text-amber-500 mx-auto mb-3" />
        <h2 className="text-base font-bold text-[#0F172A] mb-1">Analysis Telemetry Missing</h2>
        <p className="text-xs text-[#64748B] mb-4">No risk analysis record exists for this document.</p>
        <Link to="/documents" className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold inline-block">
          Return to My Documents
        </Link>
      </div>
    );
  }

  const rawPageText = analysis.page_texts ? analysis.page_texts[String(activePage)] || '' : '';
  const pageEntities = analysis.entities.filter((e) => e.page_number === activePage);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Header */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">{doc.original_filename}</h1>
            <RiskBadge level={analysis.risk_level} score={analysis.risk_score} showScore />
          </div>
          <p className="text-xs sm:text-sm text-[#64748B] flex flex-wrap items-center gap-2">
            <span>Scan Time: <strong className="text-[#0F172A] font-mono">{analysis.processing_time_ms}ms</strong></span>
            <span>•</span>
            <span>Total Pages: <strong className="text-[#0F172A] font-mono">{analysis.page_count}</strong></span>
            <span>•</span>
            <span>Type: <strong className="text-[#0F172A] font-mono">{doc.file_type.toUpperCase()}</strong></span>
            <span>•</span>
            <span>Entities Detected: <strong className="text-blue-600 font-mono font-bold">{analysis.total_entities}</strong></span>
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowAddCustomModal(true)}
            className="px-4 py-2 bg-slate-50 hover:bg-slate-100 border border-[#E2E8F0] text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold transition-colors flex items-center gap-2"
          >
            <Plus className="w-4 h-4 text-blue-600" />
            <span>Add Custom Rule</span>
          </button>

          <Link
            to={`/documents/${id}/redact`}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors flex items-center gap-2"
          >
            <EyeOff className="w-4 h-4" />
            <span>Configure Redaction</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      {/* Explainable Risk Scoring Engine Breakdown Card */}
      <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl shadow-xs">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 flex-1">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                <ShieldAlert className="w-4 h-4" />
              </div>
              <h2 className="text-sm font-bold text-[#0F172A] tracking-wide">
                Explainable Privacy Risk Score Engine
              </h2>
              <span className="text-[11px] font-mono text-[#64748B] px-2 py-0.5 rounded bg-slate-100 border border-[#E2E8F0]">
                Formula: S = 100 &times; (1 &minus; e<sup>&minus;k &times; &Sigma;W</sup>)
              </span>
            </div>
            <p className="text-xs sm:text-sm text-[#64748B] leading-relaxed max-w-3xl">
              {analysis.risk_breakdown?.explanation || 'Document evaluated against pattern recognition and presidio NLP privacy rules.'}
            </p>
          </div>

          {/* Quick Metric Matrix */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-slate-50 p-4 rounded-xl border border-[#E2E8F0]">
            <div>
              <span className="text-[10px] text-[#64748B] uppercase tracking-wider block font-semibold">Risk Index</span>
              <span className={`text-xl font-bold font-mono ${
                analysis.risk_score >= 80 ? 'text-red-600' :
                analysis.risk_score >= 60 ? 'text-amber-600' :
                analysis.risk_score >= 30 ? 'text-blue-600' : 'text-emerald-600'
              }`}>
                {analysis.risk_score}/100
              </span>
            </div>
            <div>
              <span className="text-[10px] text-[#64748B] uppercase tracking-wider block font-semibold">Critical Items</span>
              <span className="text-xl font-bold font-mono text-red-600">
                {analysis.risk_breakdown?.severities_count?.CRITICAL || 0}
              </span>
            </div>
            <div>
              <span className="text-[10px] text-[#64748B] uppercase tracking-wider block font-semibold">Diversity Factor</span>
              <span className="text-xl font-bold font-mono text-blue-600">
                {analysis.risk_breakdown?.diversity_factor || 1.0}&times;
              </span>
            </div>
            <div>
              <span className="text-[10px] text-[#64748B] uppercase tracking-wider block font-semibold">Credentials</span>
              <span className={`text-xl font-bold font-mono ${analysis.risk_breakdown?.critical_credentials_present ? 'text-red-600' : 'text-emerald-600'}`}>
                {analysis.risk_breakdown?.critical_credentials_present ? 'DETECTED' : 'CLEAR'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Main Two-Column Findings & Text Preview Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Categorized Findings List */}
        <div className="lg:col-span-5 space-y-4">
          <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl shadow-xs">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                <Search className="w-4 h-4 text-blue-600" />
                <span>Detected Sensitive Findings</span>
              </h3>
              <span className="text-xs font-mono text-[#64748B] bg-slate-100 px-2 py-0.5 rounded border border-[#E2E8F0]">
                {filteredEntities.length} of {analysis.entities.length}
              </span>
            </div>

            {/* Category Filter Tabs with Live Counts */}
            <div className="flex flex-wrap gap-1.5 mb-3 pb-3 border-b border-[#E2E8F0]">
              {(['ALL', 'Personal', 'Financial', 'Confidential', 'Other'] as const).map((cat) => {
                const count = categoryCounts[cat];
                const isActive = selectedCategory === cat;
                return (
                  <button
                    key={cat}
                    onClick={() => setSelectedCategory(cat)}
                    className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold transition-all flex items-center gap-1.5 ${
                      isActive
                        ? 'bg-blue-600 text-white shadow-xs'
                        : 'bg-slate-100 text-[#64748B] hover:text-[#0F172A] hover:bg-slate-200'
                    }`}
                  >
                    <span>{cat}</span>
                    <span className={`text-[10px] font-mono px-1 rounded ${isActive ? 'bg-blue-700 text-white' : 'bg-white text-[#64748B]'}`}>
                      {count}
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Severity Sub-filters */}
            <div className="flex items-center gap-1.5 mb-4 text-[11px]">
              <span className="text-[#64748B] text-[10px] uppercase font-bold tracking-wider mr-1">Severity:</span>
              {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map((sev) => (
                <button
                  key={sev}
                  onClick={() => setSelectedSeverity(sev)}
                  className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold transition-all ${
                    selectedSeverity === sev
                      ? 'bg-blue-100 text-blue-800 border border-blue-300'
                      : 'text-[#64748B] hover:text-[#0F172A] bg-slate-50 border border-transparent'
                  }`}
                >
                  {sev}
                </button>
              ))}
            </div>

            {/* Findings Card List */}
            <div className="space-y-2.5 max-h-[580px] overflow-y-auto pr-1">
              {filteredEntities.length === 0 ? (
                <div className="p-8 text-center text-[#64748B] bg-slate-50 rounded-xl border border-[#E2E8F0]">
                  <p className="text-xs">No sensitive findings match the selected filters.</p>
                </div>
              ) : (
                filteredEntities.map((ent) => {
                  const isSelected = selectedEntityId === ent.id;
                  const isCurrentPage = ent.page_number === activePage;
                  return (
                    <div
                      key={ent.id}
                      onClick={() => {
                        setSelectedEntityId(ent.id);
                        if (ent.page_number !== activePage) {
                          setActivePage(ent.page_number);
                        }
                      }}
                      className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                        isSelected
                          ? 'bg-blue-50/70 border-blue-500 ring-1 ring-blue-500/20 shadow-xs'
                          : 'bg-white border-[#E2E8F0] hover:border-slate-300'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-1.5">
                        <div className="flex items-center gap-2">
                          <CategoryBadge category={ent.category} />
                          <span className="text-[10px] font-mono text-[#64748B] bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                            {ent.entity_type}
                          </span>
                        </div>
                        <RiskBadge level={ent.severity} />
                      </div>

                      <p className="text-xs font-mono font-bold text-[#0F172A] tracking-wide my-1">
                        {ent.masked_value}
                      </p>

                      <p className="text-[11px] text-[#64748B] leading-normal">
                        {ent.explanation}
                      </p>

                      <div className="mt-2.5 pt-2 border-t border-slate-100 flex items-center justify-between text-[10px] text-[#64748B]">
                        <span className={`font-mono px-1.5 py-0.5 rounded ${isCurrentPage ? 'bg-blue-100 text-blue-700 font-bold' : 'bg-slate-100'}`}>
                          Page {ent.page_number}
                        </span>
                        <span className="font-mono text-[#64748B]">
                          {(ent.confidence * 100).toFixed(0)}% conf • {ent.detection_method}
                        </span>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Interactive Document Text Inspector */}
        <div className="lg:col-span-7 bg-white border border-[#E2E8F0] p-6 rounded-2xl flex flex-col h-[710px] shadow-xs">
          {/* Inspector Header with Page Navigator */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[#E2E8F0]">
            <div>
              <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                <FileText className="w-4 h-4 text-blue-600" />
                <span>Extracted Document Text Inspector</span>
              </h3>
              <p className="text-xs text-[#64748B]">
                Page {activePage} of {analysis.page_count} • {pageEntities.length} sensitive items on this page
              </p>
            </div>

            {/* Page Navigation Controls */}
            {analysis.page_count > 1 && (
              <div className="flex items-center gap-2 self-start sm:self-auto">
                <button
                  disabled={activePage <= 1}
                  onClick={() => setActivePage((prev) => Math.max(1, prev - 1))}
                  className="p-1.5 rounded-lg bg-white border border-[#E2E8F0] text-[#64748B] hover:text-[#0F172A] hover:bg-slate-50 disabled:opacity-40"
                  title="Previous Page"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>

                <div className="flex items-center gap-1">
                  {Array.from({ length: Math.min(analysis.page_count, 8) }, (_, i) => i + 1).map((p) => (
                    <button
                      key={p}
                      onClick={() => setActivePage(p)}
                      className={`w-7 h-7 rounded-lg text-xs font-mono font-bold transition-all ${
                        activePage === p
                          ? 'bg-blue-600 text-white shadow-xs'
                          : 'bg-white text-[#64748B] hover:text-[#0F172A] border border-[#E2E8F0]'
                      }`}
                    >
                      {p}
                    </button>
                  ))}
                  {analysis.page_count > 8 && <span className="text-[#64748B] font-mono text-xs px-1">...</span>}
                </div>

                <button
                  disabled={activePage >= analysis.page_count}
                  onClick={() => setActivePage((prev) => Math.min(analysis.page_count, prev + 1))}
                  className="p-1.5 rounded-lg bg-white border border-[#E2E8F0] text-[#64748B] hover:text-[#0F172A] hover:bg-slate-50 disabled:opacity-40"
                  title="Next Page"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            )}
          </div>

          {/* Active Page Entities Legend */}
          {pageEntities.length > 0 && (
            <div className="py-2.5 px-3 my-3 bg-slate-50 rounded-xl border border-[#E2E8F0] flex flex-wrap items-center gap-2 text-xs">
              <span className="text-[#64748B] text-[11px] font-semibold">Page Findings:</span>
              {pageEntities.map((ent) => {
                const isSelected = selectedEntityId === ent.id;
                return (
                  <button
                    key={ent.id}
                    onClick={() => setSelectedEntityId(ent.id)}
                    className={`px-2 py-0.5 rounded text-[11px] font-mono transition-all flex items-center gap-1.5 ${
                      isSelected
                        ? 'bg-blue-600 text-white font-bold'
                        : ent.severity === 'CRITICAL'
                        ? 'bg-red-50 text-red-700 border border-red-200'
                        : ent.severity === 'HIGH'
                        ? 'bg-amber-50 text-amber-700 border border-amber-200'
                        : 'bg-white text-[#0F172A] border border-[#E2E8F0]'
                    }`}
                  >
                    <span>{ent.masked_value}</span>
                    <span className="text-[9px] uppercase font-bold text-[#64748B]">({ent.category})</span>
                  </button>
                );
              })}
            </div>
          )}

          {/* Text Viewport with Monospace Rendering */}
          <div className="flex-1 bg-slate-50 p-4 rounded-xl border border-[#E2E8F0] overflow-y-auto font-mono text-xs text-[#0F172A] leading-relaxed whitespace-pre-wrap select-text">
            {rawPageText ? (
              <div>{rawPageText}</div>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-[#64748B]">
                <FileText className="w-8 h-8 mb-2 opacity-40" />
                <span>No extracted text content available for Page {activePage}.</span>
              </div>
            )}
          </div>

          {/* Footer Status Bar */}
          <div className="pt-3 border-t border-[#E2E8F0] flex items-center justify-between text-[11px] text-[#64748B] font-mono">
            <span>Encoding: UTF-8 • Air-gapped Extraction</span>
            <Link
              to={`/documents/${id}/redact`}
              className="text-blue-600 hover:text-blue-700 font-semibold flex items-center gap-1"
            >
              <span>Configure Redaction Masks</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
        </div>
      </div>

      {/* Add Custom Rule Modal */}
      {showAddCustomModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 max-w-md w-full shadow-lg relative space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-[#E2E8F0]">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                  <Plus className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-[#0F172A]">Add Custom Sensitive Pattern</h3>
                  <p className="text-[11px] text-[#64748B]">Designate internal code names or proprietary terms</p>
                </div>
              </div>
              <button
                onClick={() => setShowAddCustomModal(false)}
                className="text-[#64748B] hover:text-[#0F172A] p-1 rounded-lg hover:bg-slate-100"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {customError && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0 text-red-600" />
                <span>{customError}</span>
              </div>
            )}

            <form onSubmit={handleAddCustomEntity} className="space-y-4 text-xs">
              <div>
                <label className="block text-[#0F172A] font-semibold mb-1">
                  Sensitive String / Text to Target
                </label>
                <input
                  type="text"
                  required
                  value={customText}
                  onChange={(e) => setCustomText(e.target.value)}
                  placeholder="e.g. Project-Titan-X or SecretKey123"
                  className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2.5 px-3 text-xs text-[#0F172A] placeholder-[#94A3B8] focus:outline-none focus:border-blue-500 font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-[#0F172A] font-semibold mb-1">Category</label>
                  <select
                    value={customCategory}
                    onChange={(e) => setCustomCategory(e.target.value as any)}
                    className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2 px-3 text-xs text-[#0F172A] focus:outline-none focus:border-blue-500"
                  >
                    <option value="Confidential">Confidential</option>
                    <option value="Personal">Personal</option>
                    <option value="Financial">Financial</option>
                    <option value="Other">Other</option>
                  </select>
                </div>

                <div>
                  <label className="block text-[#0F172A] font-semibold mb-1">Severity Weight</label>
                  <select
                    value={customSeverity}
                    onChange={(e) => setCustomSeverity(e.target.value as any)}
                    className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2 px-3 text-xs text-[#0F172A] focus:outline-none focus:border-blue-500"
                  >
                    <option value="CRITICAL">CRITICAL (High Weight)</option>
                    <option value="HIGH">HIGH</option>
                    <option value="MEDIUM">MEDIUM</option>
                    <option value="LOW">LOW</option>
                  </select>
                </div>
              </div>

              <div className="pt-2 flex justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setShowAddCustomModal(false)}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 border border-[#E2E8F0] text-[#0F172A] rounded-xl text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmittingCustom || !customText.trim()}
                  className="px-5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold transition-all shadow-xs disabled:opacity-50"
                >
                  {isSubmittingCustom ? 'Adding Rule...' : 'Register & Rescore Document'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AnalysisPage;
