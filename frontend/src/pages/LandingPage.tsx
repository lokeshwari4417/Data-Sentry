import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Shield, 
  Lock, 
  FileCheck2, 
  Cpu, 
  EyeOff, 
  ArrowRight, 
  FileText, 
  Search, 
  CheckCircle2, 
  AlertTriangle,
  Fingerprint,
  Layers,
  ChevronDown,
  ChevronUp,
  Sparkles,
  Zap,
  Globe,
  Database,
  Check
} from 'lucide-react';

export const LandingPage: React.FC = () => {
  const [openFaq, setOpenFaq] = useState<number | null>(null);

  const toggleFaq = (idx: number) => {
    setOpenFaq(openFaq === idx ? null : idx);
  };

  return (
    <div className="min-h-screen bg-[#0B1220] text-slate-100 selection:bg-blue-600 selection:text-white">
      {/* Top Navigation Bar */}
      <header className="border-b border-[#1E293B] bg-[#0B1220]/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-teal-400 flex items-center justify-center shadow-lg shadow-blue-500/20">
              <Shield className="w-6 h-6 text-white" />
            </div>
            <div className="flex flex-col">
              <span className="font-extrabold text-2xl tracking-tight text-white leading-none">
                Data<span className="text-teal-400">Sentry</span>
              </span>
              <span className="text-[10px] font-mono text-slate-400 uppercase tracking-widest mt-0.5">
                Privacy Platform
              </span>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-300">
            <a href="#pipeline" className="hover:text-blue-400 transition-colors">Inspection Pipeline</a>
            <a href="#features" className="hover:text-blue-400 transition-colors">Defense Capabilities</a>
            <a href="#comparison" className="hover:text-blue-400 transition-colors">Forensic Comparison</a>
            <a href="#faq" className="hover:text-blue-400 transition-colors">FAQ</a>
          </nav>

          <div className="flex items-center gap-4">
            <Link
              to="/login"
              className="px-4 py-2 text-sm font-semibold text-slate-300 hover:text-white transition-colors"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="px-5 py-2.5 text-sm font-semibold text-white bg-blue-600 hover:bg-blue-500 rounded-xl shadow-lg shadow-blue-600/30 transition-all flex items-center gap-2"
            >
              <span>Get Started</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="pt-24 pb-20 px-6 max-w-7xl mx-auto text-center relative overflow-hidden">
        {/* Glow backdrop effect */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-blue-500/10 blur-[120px] rounded-full pointer-events-none" />

        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-semibold uppercase tracking-wider mb-8">
          <Lock className="w-3.5 h-3.5" />
          <span>Intelligent Personal Data Protection Platform</span>
        </div>

        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-tight md:leading-none mb-8">
          Your Documents. <br />
          <span className="bg-gradient-to-r from-blue-400 via-teal-300 to-blue-500 bg-clip-text text-transparent">
            Your Privacy. Your Control.
          </span>
        </h1>

        <p className="text-lg md:text-xl text-slate-300 max-w-2xl mx-auto mb-10 leading-relaxed font-normal">
          Identify, audit, and permanently redact personally identifiable information (PII), Indian identifiers, credentials, and financial secrets before sharing documents. Zero cloud AI leaks.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 relative z-10">
          <Link
            to="/register"
            className="w-full sm:w-auto px-8 py-4 text-base font-bold text-white bg-blue-600 hover:bg-blue-500 rounded-xl shadow-xl shadow-blue-600/30 transition-all flex items-center justify-center gap-3"
          >
            <span>Protect My Document</span>
            <ArrowRight className="w-5 h-5" />
          </Link>
          <a
            href="#pipeline"
            className="w-full sm:w-auto px-8 py-4 text-base font-semibold text-slate-300 hover:text-white bg-[#111C2E] hover:bg-[#1E293B] border border-[#1E293B] rounded-xl transition-all"
          >
            Explore System Pipeline
          </a>
        </div>

        {/* Formats banner */}
        <div className="mt-14 pt-8 border-t border-[#1E293B]/60 flex flex-wrap items-center justify-center gap-6 text-xs font-semibold text-slate-400 uppercase tracking-wider">
          <span className="text-slate-500">Supported Formats:</span>
          <span className="px-3.5 py-1.5 bg-[#111C2E] rounded-xl border border-[#1E293B] text-slate-200">PDF (.pdf)</span>
          <span className="px-3.5 py-1.5 bg-[#111C2E] rounded-xl border border-[#1E293B] text-slate-200">Word (.docx)</span>
          <span className="px-3.5 py-1.5 bg-[#111C2E] rounded-xl border border-[#1E293B] text-slate-200">Images (.png, .jpg, .tiff)</span>
        </div>

        {/* Security Metric Pill Bar */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-12 max-w-4xl mx-auto">
          <div className="bg-[#111C2E]/60 border border-[#1E293B] p-4 rounded-2xl text-center">
            <span className="text-2xl font-bold font-mono text-teal-400 block">100%</span>
            <span className="text-[11px] text-slate-400 font-semibold uppercase mt-1 block">Local Sandbox Execution</span>
          </div>
          <div className="bg-[#111C2E]/60 border border-[#1E293B] p-4 rounded-2xl text-center">
            <span className="text-2xl font-bold font-mono text-blue-400 block">0</span>
            <span className="text-[11px] text-slate-400 font-semibold uppercase mt-1 block">Cloud AI Leaks</span>
          </div>
          <div className="bg-[#111C2E]/60 border border-[#1E293B] p-4 rounded-2xl text-center">
            <span className="text-2xl font-bold font-mono text-amber-400 block">5-Point</span>
            <span className="text-[11px] text-slate-400 font-semibold uppercase mt-1 block">Forensic Verification</span>
          </div>
          <div className="bg-[#111C2E]/60 border border-[#1E293B] p-4 rounded-2xl text-center">
            <span className="text-2xl font-bold font-mono text-emerald-400 block">NIST SP</span>
            <span className="text-[11px] text-slate-400 font-semibold uppercase mt-1 block">800-88 R1 Sanitization</span>
          </div>
        </div>
      </section>

      {/* Pipeline Walkthrough */}
      <section id="pipeline" className="py-24 bg-[#111C2E]/40 border-y border-[#1E293B]">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <span className="text-xs font-bold text-teal-400 uppercase tracking-widest block mb-2">Automated Architecture</span>
            <h2 className="text-3xl md:text-4xl font-extrabold text-white">How DataSentry Operates</h2>
            <p className="text-sm text-slate-400 max-w-xl mx-auto mt-2">
              End-to-end air-gapped pipeline designed to eliminate data spills before sharing.
            </p>
          </div>

          <div className="grid md:grid-cols-4 gap-6">
            <div className="bg-[#111C2E] border border-[#1E293B] p-6 rounded-2xl space-y-4 shadow-lg hover:border-blue-500/50 transition-all">
              <div className="w-12 h-12 rounded-xl bg-blue-500/15 border border-blue-500/30 text-blue-400 flex items-center justify-center font-bold text-lg font-mono">
                01
              </div>
              <h3 className="text-base font-bold text-white">Document Ingestion</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Decomposes PDF streams, Word OpenXML archives, and scanned images. Extracts text coordinates and page structure without executable risk.
              </p>
            </div>

            <div className="bg-[#111C2E] border border-[#1E293B] p-6 rounded-2xl space-y-4 shadow-lg hover:border-teal-500/50 transition-all">
              <div className="w-12 h-12 rounded-xl bg-teal-500/15 border border-teal-500/30 text-teal-400 flex items-center justify-center font-bold text-lg font-mono">
                02
              </div>
              <h3 className="text-base font-bold text-white">AI & OCR Analysis</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Deterministic regex rules and Microsoft Presidio NLP detect Aadhaar (Verhoeff checksum), PAN, IFSC, UPI handles, Credit Cards (Luhn), and API keys.
              </p>
            </div>

            <div className="bg-[#111C2E] border border-[#1E293B] p-6 rounded-2xl space-y-4 shadow-lg hover:border-amber-500/50 transition-all">
              <div className="w-12 h-12 rounded-xl bg-amber-500/15 border border-amber-500/30 text-amber-400 flex items-center justify-center font-bold text-lg font-mono">
                03
              </div>
              <h3 className="text-base font-bold text-white">Redaction Studio</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Interactive preview studio. Choose between solid black masking, token replacement [REDACTED], category labels, or custom colors before committing.
              </p>
            </div>

            <div className="bg-[#111C2E] border border-[#1E293B] p-6 rounded-2xl space-y-4 shadow-lg hover:border-emerald-500/50 transition-all">
              <div className="w-12 h-12 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 flex items-center justify-center font-bold text-lg font-mono">
                04
              </div>
              <h3 className="text-base font-bold text-white">Forensic Verification</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Underlying font glyphs and XML strings are purged with non-incremental saving. 5-point post-scan guarantees zero residual leaks.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Core Capabilities Grid */}
      <section id="features" className="py-24 max-w-7xl mx-auto px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold text-teal-400 uppercase tracking-widest block mb-2">Defense Capabilities</span>
          <h2 className="text-3xl md:text-4xl font-extrabold text-white">Engineered For Zero Data Leakage</h2>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <div className="bg-[#111C2E] border border-[#1E293B] p-8 rounded-3xl space-y-4 shadow-xl">
            <div className="w-12 h-12 rounded-xl bg-teal-500/10 text-teal-400 flex items-center justify-center">
              <Fingerprint className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Indian Entity Recognizers</h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Algorithmic Verhoeff checksum validation for Aadhaar numbers, PAN status checking (4th char taxpayer status), RBI IFSC routing validation, UPI handles, Voter ID, and Driver's Licenses across 36 states and UTs.
            </p>
          </div>

          <div className="bg-[#111C2E] border border-[#1E293B] p-8 rounded-3xl space-y-4 shadow-xl">
            <div className="w-12 h-12 rounded-xl bg-blue-500/10 text-blue-400 flex items-center justify-center">
              <EyeOff className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Permanent Glyph Scrubbing</h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Not merely visual overlays. Underlying PDF font streams, text operators, link annotation URIs, and Word OpenXML runs are permanently expunged. Re-opening or copy-pasting reveals zero residual data.
            </p>
          </div>

          <div className="bg-[#111C2E] border border-[#1E293B] p-8 rounded-3xl space-y-4 shadow-xl">
            <div className="w-12 h-12 rounded-xl bg-purple-500/10 text-purple-400 flex items-center justify-center">
              <Shield className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-white">Explainable Risk Scoring</h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              0–100 normalized privacy risk score calculated using mathematical formula S = 100 &times; (1 &minus; e<sup>&minus;k &times; &Sigma;W</sup>) accounting for category diversity, entity severity, repeated exposure damping, and critical credentials presence.
            </p>
          </div>
        </div>
      </section>

      {/* Forensic Comparison Table */}
      <section id="comparison" className="py-20 bg-[#111C2E]/30 border-y border-[#1E293B]">
        <div className="max-w-5xl mx-auto px-6">
          <div className="text-center mb-12">
            <span className="text-xs font-bold text-teal-400 uppercase tracking-widest block mb-2">Forensic Benchmark</span>
            <h2 className="text-2xl md:text-3xl font-extrabold text-white">Why Standard PDF Editors Fail</h2>
          </div>

          <div className="bg-[#111C2E] border border-[#1E293B] rounded-2xl overflow-hidden shadow-2xl">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#1E293B] bg-[#0B1220]/60 text-slate-400 uppercase font-bold tracking-wider">
                    <th className="py-4 px-6">Security Characteristic</th>
                    <th className="py-4 px-6 text-red-400">Basic PDF Editors</th>
                    <th className="py-4 px-6 text-teal-400">DataSentry Platform</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1E293B]/60 text-slate-300">
                  <tr>
                    <td className="py-4 px-6 font-semibold text-white">Underlying Text Stream</td>
                    <td className="py-4 px-6 text-red-400">Visual black box overlay; text remains copyable</td>
                    <td className="py-4 px-6 text-emerald-400 font-semibold flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-400" />
                      <span>Glyphs & streams permanently destroyed</span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-4 px-6 font-semibold text-white">Indian Entity Checksums</td>
                    <td className="py-4 px-6 text-red-400">No support / false positives on all 12-digit numbers</td>
                    <td className="py-4 px-6 text-emerald-400 font-semibold flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-400" />
                      <span>Verhoeff algorithm & PAN status validation</span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-4 px-6 font-semibold text-white">Post-Redaction Leak Verification</td>
                    <td className="py-4 px-6 text-red-400">None</td>
                    <td className="py-4 px-6 text-emerald-400 font-semibold flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-400" />
                      <span>5-Point forensic re-scan & XML byte inspection</span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-4 px-6 font-semibold text-white">Incremental Revisions</td>
                    <td className="py-4 px-6 text-red-400">Preserves original content in PDF trailer revisions</td>
                    <td className="py-4 px-6 text-emerald-400 font-semibold flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-400" />
                      <span>Garbage=4 non-incremental purge & clean save</span>
                    </td>
                  </tr>
                  <tr>
                    <td className="py-4 px-6 font-semibold text-white">Audit & Certification Trail</td>
                    <td className="py-4 px-6 text-red-400">None</td>
                    <td className="py-4 px-6 text-emerald-400 font-semibold flex items-center gap-1.5">
                      <Check className="w-4 h-4 text-emerald-400" />
                      <span>PDF compliance certificate with SHA-256 seal</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section id="faq" className="py-24 max-w-4xl mx-auto px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold text-teal-400 uppercase tracking-widest block mb-2">Clarifications</span>
          <h2 className="text-3xl font-extrabold text-white">Frequently Asked Questions</h2>
        </div>

        <div className="space-y-4">
          {[
            {
              q: 'Are my uploaded documents sent to third-party generative AI models (OpenAI, Gemini)?',
              a: 'No. DataSentry runs all NLP recognition, Presidio analyzers, Tesseract OCR, and redaction logic strictly on your local host server. No uploaded documents or extracted sensitive tokens are ever transmitted to external AI APIs.',
            },
            {
              q: 'Can a recipient select and copy text under a redacted black box?',
              a: 'No. Unlike basic PDF markup tools that simply draw black rectangles over top of text, DataSentry irreversibly scrubs font glyphs, PDF stream objects, and OpenXML word runs. The text is physically expunged from the file bytes.',
            },
            {
              q: 'What does the 5-point forensic verification guarantee?',
              a: 'The verification suite extracts text from the finished document, scans raw OpenXML tags and PDF byte streams, audits metadata sanitization, and verifies that zero residual instances of the target sensitive items exist in the output before certifying.',
            },
            {
              q: 'How does the explainable privacy risk score work?',
              a: 'Rather than simply summing detected counts, DataSentry normalizes findings to an index from 0 to 100 based on severity weightings, repeated exposure damping, domain diversity, and presence of critical credentials.',
            },
          ].map((item, idx) => {
            const isOpen = openFaq === idx;
            return (
              <div
                key={idx}
                className="bg-[#111C2E] border border-[#1E293B] rounded-2xl overflow-hidden transition-all"
              >
                <button
                  onClick={() => toggleFaq(idx)}
                  className="w-full p-5 text-left flex items-center justify-between text-sm font-bold text-white hover:text-blue-400 transition-colors"
                >
                  <span>{item.q}</span>
                  {isOpen ? <ChevronUp className="w-4 h-4 text-teal-400 shrink-0" /> : <ChevronDown className="w-4 h-4 text-slate-400 shrink-0" />}
                </button>
                {isOpen && (
                  <div className="px-5 pb-5 text-xs text-slate-300 leading-relaxed border-t border-[#1E293B]/60 pt-3">
                    {item.a}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </section>

      {/* Bottom CTA Banner */}
      <section className="py-20 bg-gradient-to-t from-[#0B1220] to-[#111C2E] border-t border-[#1E293B]">
        <div className="max-w-4xl mx-auto px-6 text-center space-y-6">
          <h2 className="text-3xl md:text-4xl font-extrabold text-white">
            Ready to Protect Your Confidential Documents?
          </h2>
          <p className="text-sm text-slate-400 max-w-xl mx-auto">
            Audit your files locally with deterministic privacy rules and complete irreversible redaction before sharing.
          </p>
          <div className="pt-2">
            <Link
              to="/register"
              className="inline-flex items-center gap-2 px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-sm font-bold shadow-xl shadow-blue-600/30 transition-all"
            >
              <span>Protect My Document</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#1E293B] bg-[#070B14] py-12 px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-6 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <Shield className="w-4 h-4 text-blue-500" />
            <span className="font-semibold text-slate-400">DataSentry</span>
            <span>– Protect Your Data Before You Share.</span>
          </div>
          <p>© 2026 DataSentry. Final-Year Computer Science Engineering Project.</p>
        </div>
      </footer>
    </div>
  );
};
