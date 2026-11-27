import React, { useEffect, useState, useMemo } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../services/api';
import { DocumentAnalysis, DetectedEntity, DocumentItem } from '../types';
import { 
  ShieldCheck, 
  EyeOff, 
  CheckSquare, 
  Square, 
  FileText, 
  Plus, 
  AlertCircle,
  ArrowRight,
  Sliders,
  AlertTriangle,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import { CategoryBadge } from '../components/ui/CategoryBadge';
import { RiskBadge } from '../components/ui/RiskBadge';

export const RedactionWorkspacePage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [doc, setDoc] = useState<DocumentItem | null>(null);
  const [analysis, setAnalysis] = useState<DocumentAnalysis | null>(null);
  const [selectedEntityIds, setSelectedEntityIds] = useState<Set<string>>(new Set());
  const [redactionStyle, setRedactionStyle] = useState<'SOLID_BLACK' | 'CUSTOM_COLOR' | 'TEXT_REDACTED' | 'CATEGORY_LABEL'>('SOLID_BLACK');
  const [customColor, setCustomColor] = useState<string>('#000000');
  const [replacementText, setReplacementText] = useState<string>('[REDACTED]');
  
  // Custom manual sensitive text input
  const [customText, setCustomText] = useState<string>('');
  const [customCategory, setCustomCategory] = useState<string>('Confidential');
  
  // View mode: 'list' | 'preview'
  const [viewMode, setViewMode] = useState<'list' | 'preview'>('list');
  const [previewPage, setPreviewPage] = useState<number>(1);

  // Execution modal state
  const [showConfirmModal, setShowConfirmModal] = useState<boolean>(false);
  const [isRedacting, setIsRedacting] = useState<boolean>(false);
  const [error, setError] = useState<string>('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchData = async () => {
      if (!id) return;
      try {
        const [docRes, analysisRes] = await Promise.all([
          api.get(`/documents/${id}`),
          api.get(`/documents/${id}/analysis`),
        ]);
        setDoc(docRes.data);
        setAnalysis(analysisRes.data);
        
        // Default to selecting all detected sensitive entities for zero-leak default
        const allIds = new Set<string>(analysisRes.data.entities.map((e: DetectedEntity) => e.id));
        setSelectedEntityIds(allIds);
      } catch (err) {
        console.error('Failed to load document for redaction', err);
      }
    };
    fetchData();
  }, [id]);

  const toggleSelectAll = () => {
    if (!analysis) return;
    if (selectedEntityIds.size === analysis.entities.length) {
      setSelectedEntityIds(new Set());
    } else {
      setSelectedEntityIds(new Set(analysis.entities.map((e) => e.id)));
    }
  };

  const selectCriticalOnly = () => {
    if (!analysis) return;
    const criticalIds = analysis.entities
      .filter((e) => e.severity === 'CRITICAL')
      .map((e) => e.id);
    setSelectedEntityIds(new Set(criticalIds));
  };

  const selectHighAndCritical = () => {
    if (!analysis) return;
    const ids = analysis.entities
      .filter((e) => e.severity === 'CRITICAL' || e.severity === 'HIGH')
      .map((e) => e.id);
    setSelectedEntityIds(new Set(ids));
  };

  const toggleEntity = (entityId: string) => {
    const next = new Set(selectedEntityIds);
    if (next.has(entityId)) {
      next.delete(entityId);
    } else {
      next.add(entityId);
    }
    setSelectedEntityIds(next);
  };

  const handleAddCustomEntity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!customText.trim() || !id) return;

    try {
      await api.post(`/documents/${id}/custom-entity`, {
        text: customText.trim(),
        category: customCategory,
        entity_type: 'CUSTOM_USER_DESIGNATED',
        page_number: 1,
        severity: 'HIGH',
      });
      // Refresh analysis
      const analysisRes = await api.get(`/documents/${id}/analysis`);
      setAnalysis(analysisRes.data);
      setCustomText('');
      // Select the newly added item
      setSelectedEntityIds(new Set(analysisRes.data.entities.map((ent: DetectedEntity) => ent.id)));
    } catch (err: any) {
      alert('Failed to add custom sensitive region.');
    }
  };

  const handleExecutePermanentRedaction = async () => {
    if (!id || selectedEntityIds.size === 0) {
      setError('Please select at least one sensitive entity to redact.');
      return;
    }

    setIsRedacting(true);
    setError('');

    try {
      const selections = Array.from(selectedEntityIds).map((entity_id) => ({
        entity_id,
        action: 'REDACT',
      }));

      await api.post(`/documents/${id}/redact`, {
        redaction_style: redactionStyle,
        custom_color: customColor,
        replacement_text: replacementText,
        selections,
      });

      // Navigate to verification screen
      navigate(`/documents/${id}/verification`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to complete permanent redaction.');
      setIsRedacting(false);
      setShowConfirmModal(false);
    }
  };

  // Build simulated redacted preview text for current page
  const simulatedRedactedText = useMemo(() => {
    if (!analysis || !analysis.page_texts) return '';
    const rawText = analysis.page_texts[String(previewPage)] || '';
    if (!rawText) return '';

    // Get selected entities on this page
    const pageSelectedEntities = analysis.entities.filter(
      (e) => e.page_number === previewPage && selectedEntityIds.has(e.id)
    );

    let text = rawText;
    // Replace occurrences with redaction style representation
    for (const ent of pageSelectedEntities) {
      const target = ent.text || ent.masked_value;
      if (!target) continue;

      let replacement = '[REDACTED]';
      if (redactionStyle === 'SOLID_BLACK') {
        replacement = '█'.repeat(Math.max(6, target.length));
      } else if (redactionStyle === 'CATEGORY_LABEL') {
        replacement = `[${ent.entity_type}_REDACTED]`;
      } else if (redactionStyle === 'CUSTOM_COLOR') {
        replacement = `■`.repeat(Math.max(6, target.length));
      }

      // Safe replace all
      text = text.split(target).join(replacement);
    }

    return text;
  }, [analysis, previewPage, selectedEntityIds, redactionStyle]);

  if (!doc || !analysis) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin" />
        <span className="text-xs font-medium text-[#64748B]">Loading redaction workspace...</span>
      </div>
    );
  }

  const rawPreviewText = analysis.page_texts ? analysis.page_texts[String(previewPage)] || '' : '';

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header Bar */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">
              Redaction Studio
            </h1>
            <span className="px-2.5 py-1 rounded-full text-[11px] font-mono font-semibold bg-blue-50 text-blue-700 border border-blue-200">
              PERMANENT PURGE
            </span>
          </div>
          <p className="text-xs sm:text-sm text-[#64748B] mt-1">
            Configure masking styles and select items to permanently sanitize from <strong className="text-[#0F172A]">{doc.original_filename}</strong>
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            to={`/documents/${id}`}
            className="px-4 py-2 bg-slate-50 hover:bg-slate-100 border border-[#E2E8F0] text-[#0F172A] rounded-xl text-xs sm:text-sm font-semibold transition-colors"
          >
            Back to Findings
          </Link>

          <button
            onClick={() => setShowConfirmModal(true)}
            disabled={isRedacting || selectedEntityIds.size === 0}
            className="px-5 py-2 bg-red-600 hover:bg-red-700 active:bg-red-800 text-white rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            <EyeOff className="w-4 h-4" />
            <span>Apply Permanent Redaction ({selectedEntityIds.size})</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 flex items-center gap-3 text-red-700 text-xs sm:text-sm">
          <AlertCircle className="w-5 h-5 shrink-0 text-red-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Main Studio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Style Config, Impact Meter & Custom Rules */}
        <div className="lg:col-span-4 space-y-5">
          {/* Style Configuration Card */}
          <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl space-y-4 shadow-xs">
            <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
              <Sliders className="w-4 h-4 text-blue-600" />
              <span>Redaction Masking Style</span>
            </h3>

            <div className="space-y-2.5">
              {[
                { 
                  id: 'SOLID_BLACK', 
                  title: 'Solid Black Box', 
                  desc: 'Destructive black fill rectangle over bounding box',
                  preview: <div className="w-8 h-4 bg-black rounded-xs" />
                },
                { 
                  id: 'TEXT_REDACTED', 
                  title: 'Token Replacement', 
                  desc: 'Replaces character runs with [REDACTED]',
                  preview: <span className="font-mono text-[10px] text-red-700 font-bold bg-red-50 px-1 py-0.5 rounded border border-red-200">[REDACTED]</span>
                },
                { 
                  id: 'CATEGORY_LABEL', 
                  title: 'Category Label Token', 
                  desc: 'Replaces with [AADHAAR_REDACTED], [PAN], etc.',
                  preview: <span className="font-mono text-[10px] text-blue-700 font-bold bg-blue-50 px-1 py-0.5 rounded border border-blue-200">[LABEL]</span>
                },
                { 
                  id: 'CUSTOM_COLOR', 
                  title: 'Custom Solid Color', 
                  desc: 'Custom opaque overlay rectangle',
                  preview: <div className="w-8 h-4 rounded-xs border border-slate-300" style={{ backgroundColor: customColor }} />
                },
              ].map((style) => (
                <label
                  key={style.id}
                  className={`flex items-start justify-between gap-3 p-3 rounded-xl border cursor-pointer transition-all ${
                    redactionStyle === style.id
                      ? 'border-blue-500 bg-blue-50/70 ring-1 ring-blue-500/20'
                      : 'border-[#E2E8F0] bg-white hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <input
                      type="radio"
                      name="redactionStyle"
                      value={style.id}
                      checked={redactionStyle === style.id}
                      onChange={() => setRedactionStyle(style.id as any)}
                      className="mt-0.5 text-blue-600 focus:ring-0"
                    />
                    <div>
                      <span className="text-xs font-semibold text-[#0F172A] block">{style.title}</span>
                      <span className="text-[11px] text-[#64748B] leading-tight block mt-0.5">{style.desc}</span>
                    </div>
                  </div>
                  <div className="shrink-0 pt-0.5">
                    {style.preview}
                  </div>
                </label>
              ))}
            </div>

            {redactionStyle === 'CUSTOM_COLOR' && (
              <div className="pt-2 flex items-center justify-between p-3 bg-slate-50 rounded-xl border border-[#E2E8F0]">
                <span className="text-xs text-[#0F172A] font-medium">Choose Mask Hex Color:</span>
                <div className="flex items-center gap-2">
                  <input
                    type="color"
                    value={customColor}
                    onChange={(e) => setCustomColor(e.target.value)}
                    className="w-8 h-8 rounded border border-[#E2E8F0] bg-transparent cursor-pointer"
                  />
                  <span className="font-mono text-xs text-[#0F172A] uppercase">{customColor}</span>
                </div>
              </div>
            )}
          </div>

          {/* Real-Time Impact Metric Card */}
          <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl space-y-3 shadow-xs">
            <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              <span>Redaction Impact Analysis</span>
            </h3>

            <div className="space-y-2 text-xs">
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <span className="text-[#64748B]">Total Entities Targeted:</span>
                <span className="font-mono font-bold text-[#0F172A]">{selectedEntityIds.size} / {analysis.entities.length}</span>
              </div>
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <span className="text-[#64748B]">Target Coverage:</span>
                <span className="font-mono font-bold text-blue-600">
                  {analysis.entities.length > 0 ? ((selectedEntityIds.size / analysis.entities.length) * 100).toFixed(0) : 0}%
                </span>
              </div>
              <div className="flex items-center justify-between pb-2 border-b border-slate-100">
                <span className="text-[#64748B]">Estimated Residual Risk:</span>
                <span className={`font-mono font-bold ${selectedEntityIds.size === analysis.entities.length ? 'text-emerald-600' : 'text-amber-600'}`}>
                  {selectedEntityIds.size === analysis.entities.length ? '0 (LOW / SAFE)' : 'MODERATE (Untargeted items remain)'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#64748B]">Sanitization Standard:</span>
                <span className="font-mono text-[10px] text-[#0F172A]">NIST SP 800-88 R1</span>
              </div>
            </div>
          </div>

          {/* Custom Region Quick Adder */}
          <div className="bg-white border border-[#E2E8F0] p-5 rounded-2xl space-y-3 shadow-xs">
            <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
              <Plus className="w-4 h-4 text-blue-600" />
              <span>Target Custom Sensitive Phrase</span>
            </h3>

            <form onSubmit={handleAddCustomEntity} className="space-y-3">
              <input
                type="text"
                value={customText}
                onChange={(e) => setCustomText(e.target.value)}
                placeholder="Target exact text (e.g. secret name)"
                className="w-full bg-slate-50 border border-[#E2E8F0] rounded-xl py-2 px-3 text-xs text-[#0F172A] placeholder-[#94A3B8] focus:outline-none focus:border-blue-500 font-mono"
              />
              <div className="flex gap-2">
                <select
                  value={customCategory}
                  onChange={(e) => setCustomCategory(e.target.value)}
                  className="bg-slate-50 border border-[#E2E8F0] rounded-xl py-1.5 px-3 text-xs text-[#0F172A] focus:outline-none"
                >
                  <option value="Confidential">Confidential</option>
                  <option value="Personal">Personal</option>
                  <option value="Financial">Financial</option>
                  <option value="Other">Other</option>
                </select>
                <button
                  type="submit"
                  disabled={!customText.trim()}
                  className="flex-1 py-1.5 px-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold disabled:opacity-50 transition-colors"
                >
                  Target Term
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Right Column: Entity Checkbox List & Side-by-Side Verification Preview */}
        <div className="lg:col-span-8 bg-white border border-[#E2E8F0] p-6 rounded-2xl flex flex-col shadow-xs space-y-4">
          {/* Top Bar with Mode Switcher & Bulk Selectors */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-[#E2E8F0]">
            {/* View Mode Toggle */}
            <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl">
              <button
                onClick={() => setViewMode('list')}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  viewMode === 'list'
                    ? 'bg-white text-blue-600 shadow-xs'
                    : 'text-[#64748B] hover:text-[#0F172A]'
                }`}
              >
                Target Items ({selectedEntityIds.size})
              </button>
              <button
                onClick={() => setViewMode('preview')}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  viewMode === 'preview'
                    ? 'bg-white text-blue-600 shadow-xs'
                    : 'text-[#64748B] hover:text-[#0F172A]'
                }`}
              >
                Side-by-Side Preview
              </button>
            </div>

            {/* Bulk Selection Actions */}
            <div className="flex flex-wrap items-center gap-1.5 text-xs">
              <button
                onClick={toggleSelectAll}
                className="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-[#0F172A] font-medium"
              >
                {selectedEntityIds.size === analysis.entities.length ? 'Deselect All' : 'Select All'}
              </button>
              <button
                onClick={selectCriticalOnly}
                className="px-2.5 py-1 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 font-medium border border-red-200"
              >
                Critical Only
              </button>
              <button
                onClick={selectHighAndCritical}
                className="px-2.5 py-1 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-700 font-medium border border-amber-200"
              >
                High + Critical
              </button>
            </div>
          </div>

          {/* Mode 1: Entity Target Checkbox List */}
          {viewMode === 'list' && (
            <div className="space-y-3 overflow-y-auto max-h-[580px] pr-2">
              {analysis.entities.map((ent) => {
                const isChecked = selectedEntityIds.has(ent.id);
                return (
                  <div
                    key={ent.id}
                    onClick={() => toggleEntity(ent.id)}
                    className={`p-4 rounded-xl border cursor-pointer transition-all flex items-start gap-3.5 ${
                      isChecked
                        ? 'border-blue-400 bg-blue-50/50 ring-1 ring-blue-400/20 shadow-xs'
                        : 'border-[#E2E8F0] bg-white opacity-60 hover:opacity-100'
                    }`}
                  >
                    <div className="pt-0.5">
                      {isChecked ? (
                        <CheckSquare className="w-4 h-4 text-blue-600" />
                      ) : (
                        <Square className="w-4 h-4 text-[#94A3B8]" />
                      )}
                    </div>

                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-1">
                        <div className="flex items-center gap-2">
                          <CategoryBadge category={ent.category} />
                          <span className="font-mono text-xs font-bold text-[#0F172A]">
                            {ent.masked_value}
                          </span>
                        </div>
                        <RiskBadge level={ent.severity} />
                      </div>

                      <p className="text-xs text-[#64748B] mt-1">
                        {ent.explanation}
                      </p>

                      <div className="mt-2.5 flex items-center justify-between text-[10px] text-[#64748B] font-mono">
                        <span>Target: {ent.entity_type}</span>
                        <span>Page {ent.page_number} • {(ent.confidence * 100).toFixed(0)}% confidence • {ent.detection_method}</span>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* Mode 2: Side-by-Side Simulation Preview */}
          {viewMode === 'preview' && (
            <div className="space-y-4">
              {/* Page Navigator for Preview */}
              <div className="flex items-center justify-between bg-slate-50 p-3 rounded-xl border border-[#E2E8F0]">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold text-[#0F172A]">Simulated Page View:</span>
                  <span className="text-xs font-mono text-blue-600 font-bold">Page {previewPage} of {analysis.page_count}</span>
                </div>

                {analysis.page_count > 1 && (
                  <div className="flex items-center gap-1.5">
                    <button
                      disabled={previewPage <= 1}
                      onClick={() => setPreviewPage((p) => Math.max(1, p - 1))}
                      className="p-1 rounded bg-white border border-[#E2E8F0] text-[#64748B] hover:text-[#0F172A] disabled:opacity-40"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </button>
                    <button
                      disabled={previewPage >= analysis.page_count}
                      onClick={() => setPreviewPage((p) => Math.min(analysis.page_count, p + 1))}
                      className="p-1 rounded bg-white border border-[#E2E8F0] text-[#64748B] hover:text-[#0F172A] disabled:opacity-40"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>

              {/* Side-by-Side Comparison Container */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Source Column */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-xs font-semibold text-[#64748B]">
                    <span>Source Document Text</span>
                    <span className="font-mono text-[10px] text-slate-500">ORIGINAL</span>
                  </div>
                  <div className="h-[460px] bg-slate-50 p-4 rounded-xl border border-[#E2E8F0] overflow-y-auto font-mono text-xs text-[#0F172A] leading-relaxed whitespace-pre-wrap select-text">
                    {rawPreviewText || 'No text extracted on this page.'}
                  </div>
                </div>

                {/* Redacted Simulation Column */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-xs font-semibold text-blue-700">
                    <span>Simulated Redaction Output</span>
                    <span className="font-mono text-[10px] text-blue-600">SCRUBBED</span>
                  </div>
                  <div className="h-[460px] bg-blue-50/40 p-4 rounded-xl border border-blue-200 overflow-y-auto font-mono text-xs text-blue-950 leading-relaxed whitespace-pre-wrap select-text">
                    {simulatedRedactedText || 'No text extracted on this page.'}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Confirmation Modal Before Permanent Execution */}
      {showConfirmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 max-w-lg w-full shadow-lg relative space-y-5">
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-xl bg-red-50 text-red-600 flex items-center justify-center shrink-0 border border-red-100">
                <AlertTriangle className="w-6 h-6" />
              </div>
              <div className="space-y-1">
                <h3 className="text-base font-bold text-[#0F172A]">Confirm Permanent Document Redaction</h3>
                <p className="text-xs text-[#64748B] leading-relaxed">
                  This operation will permanently purge {selectedEntityIds.size} sensitive entities from the document stream. 
                  Underlying font glyphs, OpenXML run elements, and EXIF/XMP metadata will be destroyed.
                </p>
              </div>
            </div>

            <div className="p-3.5 bg-slate-50 rounded-xl border border-[#E2E8F0] space-y-2 text-xs">
              <div className="flex justify-between text-[#0F172A]">
                <span className="text-[#64748B]">Selected Redaction Style:</span>
                <span className="font-mono font-bold">{redactionStyle}</span>
              </div>
              <div className="flex justify-between text-[#0F172A]">
                <span className="text-[#64748B]">Sanitization Standard:</span>
                <span className="font-mono text-blue-600 font-semibold">PDF Glyph Scrubbing & Clean Re-encode</span>
              </div>
              <div className="flex justify-between text-[#0F172A]">
                <span className="text-[#64748B]">Subsequent Action:</span>
                <span className="font-mono text-[#64748B]">Automatic 5-Point Forensic Leak Verification</span>
              </div>
            </div>

            <div className="flex justify-end gap-3 pt-2">
              <button
                type="button"
                disabled={isRedacting}
                onClick={() => setShowConfirmModal(false)}
                className="px-4 py-2 bg-slate-100 hover:bg-slate-200 border border-[#E2E8F0] text-[#0F172A] rounded-xl text-xs font-semibold"
              >
                Cancel & Review
              </button>
              <button
                type="button"
                disabled={isRedacting}
                onClick={handleExecutePermanentRedaction}
                className="px-5 py-2 bg-red-600 hover:bg-red-700 text-white rounded-xl text-xs font-semibold transition-colors shadow-xs flex items-center gap-2 disabled:opacity-50"
              >
                <EyeOff className="w-4 h-4" />
                <span>{isRedacting ? 'Executing Permanent Scrubbing...' : 'Confirm & Redact Permanently'}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default RedactionWorkspacePage;
