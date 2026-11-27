import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { DashboardOverview } from '../types';
import { 
  FileText, 
  ShieldAlert, 
  ShieldCheck, 
  AlertTriangle, 
  UploadCloud, 
  Activity,
  ArrowRight,
  HardDrive,
  Clock,
  CheckCircle2,
  PieChart as PieIcon,
  Sparkles
} from 'lucide-react';
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer, 
  Tooltip as RechartsTooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis
} from 'recharts';

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [activities, setActivities] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const [overviewRes, activityRes] = await Promise.all([
          api.get('/dashboard/overview'),
          api.get('/dashboard/activity?limit=6')
        ]);
        setData(overviewRes.data);
        setActivities(activityRes.data || []);
      } catch (err) {
        console.error('Failed to load dashboard data', err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin" />
        <p className="text-xs text-[#64748B] font-medium">Loading vault telemetry...</p>
      </div>
    );
  }

  const isVaultEmpty = !data || data.total_documents === 0;

  // Prepare chart data
  const riskChartData = data?.risk_distribution
    ? Object.entries(data.risk_distribution).map(([level, count]) => ({
        name: level,
        value: count,
      }))
    : [];

  const RISK_COLORS: Record<string, string> = {
    LOW: '#16A34A',
    MEDIUM: '#F59E0B',
    HIGH: '#EA580C',
    CRITICAL: '#DC2626',
  };

  const categoryChartData = data?.category_distribution
    ? Object.entries(data.category_distribution).map(([category, count]) => ({
        category,
        count,
      }))
    : [];

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Banner / Welcome Row */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl sm:text-2xl font-bold text-[#0F172A] tracking-tight">
              Personal Data Protection Vault
            </h1>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
              <Sparkles className="w-3 h-3 text-blue-600" />
              On-Device
            </span>
          </div>
          <p className="text-xs sm:text-sm text-[#64748B] mt-1">
            Detect confidential data, evaluate privacy exposure, and permanently sanitize documents before sharing.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-blue-600 hover:bg-blue-700 active:bg-blue-800 text-white rounded-xl text-xs sm:text-sm font-semibold shadow-xs transition-colors shrink-0"
          >
            <UploadCloud className="w-4 h-4" />
            <span>Scan Document</span>
          </Link>
        </div>
      </div>

      {isVaultEmpty ? (
        /* Empty State */
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-12 text-center max-w-xl mx-auto my-8 shadow-xs">
          <div className="w-16 h-16 rounded-2xl bg-blue-50 border border-blue-100 flex items-center justify-center mx-auto mb-4 text-blue-600">
            <ShieldCheck className="w-8 h-8" />
          </div>
          <h2 className="text-lg font-bold text-[#0F172A] mb-1">Your Vault is Ready</h2>
          <p className="text-xs text-[#64748B] leading-relaxed mb-6">
            Upload your first PDF, Word document, or image to scan for Aadhaar, PAN, financial records, and confidential credentials. All processing stays strictly on your computer.
          </p>
          <Link
            to="/upload"
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow-xs transition-colors"
          >
            <UploadCloud className="w-4 h-4" />
            <span>Protect First Document</span>
          </Link>
        </div>
      ) : (
        <>
          {/* 5 Key Metric Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {/* Scanned Documents */}
            <div className="bg-white border border-[#E2E8F0] p-4 sm:p-5 rounded-2xl shadow-xs hover:border-blue-300 transition-colors">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-[#64748B]">Scanned Documents</span>
                <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                  <FileText className="w-4 h-4" />
                </div>
              </div>
              <div className="text-2xl font-bold text-[#0F172A]">{data?.total_documents}</div>
              <span className="text-[11px] text-[#64748B] mt-1 block">Inspected files</span>
            </div>

            {/* Sensitive Entities */}
            <div className="bg-white border border-[#E2E8F0] p-4 sm:p-5 rounded-2xl shadow-xs hover:border-amber-300 transition-colors">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-[#64748B]">Entities Detected</span>
                <div className="w-8 h-8 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
                  <ShieldAlert className="w-4 h-4" />
                </div>
              </div>
              <div className="text-2xl font-bold text-[#0F172A]">{data?.total_entities_detected}</div>
              <span className="text-[11px] text-[#64748B] mt-1 block">PII & credentials</span>
            </div>

            {/* High-Risk Files */}
            <div className="bg-white border border-[#E2E8F0] p-4 sm:p-5 rounded-2xl shadow-xs hover:border-red-300 transition-colors">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-[#64748B]">High-Risk Files</span>
                <div className="w-8 h-8 rounded-lg bg-red-50 text-red-600 flex items-center justify-center">
                  <AlertTriangle className="w-4 h-4" />
                </div>
              </div>
              <div className="text-2xl font-bold text-[#0F172A]">{data?.high_risk_documents}</div>
              <span className="text-[11px] text-[#64748B] mt-1 block">Risk Score &ge; 60</span>
            </div>

            {/* Protected Documents */}
            <div className="bg-white border border-[#E2E8F0] p-4 sm:p-5 rounded-2xl shadow-xs hover:border-emerald-300 transition-colors">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-[#64748B]">Protected Files</span>
                <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
                  <ShieldCheck className="w-4 h-4" />
                </div>
              </div>
              <div className="text-2xl font-bold text-[#0F172A]">{data?.documents_protected}</div>
              <span className="text-[11px] text-[#64748B] mt-1 block">Permanently sanitized</span>
            </div>

            {/* Average Privacy Risk */}
            <div className="bg-white border border-[#E2E8F0] p-4 sm:p-5 rounded-2xl shadow-xs hover:border-blue-300 transition-colors">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-[#64748B]">Average Risk Score</span>
                <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
                  <Activity className="w-4 h-4" />
                </div>
              </div>
              <div className="text-2xl font-bold text-[#0F172A]">{data?.average_risk_score} <span className="text-xs text-[#64748B] font-normal">/ 100</span></div>
              <span className="text-[11px] text-[#64748B] mt-1 block">Overall exposure index</span>
            </div>
          </div>

          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Risk Distribution Chart */}
            <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl shadow-xs flex flex-col">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                  <PieIcon className="w-4 h-4 text-blue-600" />
                  <span>Risk Distribution</span>
                </h3>
                <span className="text-xs font-medium text-[#64748B]">Across Vault</span>
              </div>

              <div className="h-56 w-full relative">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={riskChartData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      innerRadius={55}
                      outerRadius={75}
                      paddingAngle={3}
                    >
                      {riskChartData.map((entry) => (
                        <Cell key={`cell-${entry.name}`} fill={RISK_COLORS[entry.name] || '#64748B'} />
                      ))}
                    </Pie>
                    <RechartsTooltip
                      contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E8F0', borderRadius: '8px', fontSize: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                      itemStyle={{ color: '#0F172A' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Legend */}
              <div className="grid grid-cols-2 gap-2 mt-2 pt-3 border-t border-[#E2E8F0] text-xs">
                {Object.entries(data?.risk_distribution || {}).map(([level, count]) => (
                  <div key={level} className="flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-slate-50 border border-slate-100">
                    <div className="flex items-center gap-1.5">
                      <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: RISK_COLORS[level] }} />
                      <span className="text-[#0F172A] font-medium text-[11px]">{level}</span>
                    </div>
                    <span className="font-bold text-[#0F172A] text-[11px]">{count}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Category Breakdown Chart */}
            <div className="bg-white border border-[#E2E8F0] p-6 rounded-2xl shadow-xs lg:col-span-2 flex flex-col">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                  <Activity className="w-4 h-4 text-blue-600" />
                  <span>Exposures by Category</span>
                </h3>
                <span className="text-xs text-[#64748B]">All Document Detections</span>
              </div>

              <div className="h-56 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={categoryChartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <XAxis dataKey="category" stroke="#64748B" fontSize={11} tickLine={false} />
                    <YAxis stroke="#64748B" fontSize={11} tickLine={false} />
                    <RechartsTooltip
                      contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E8F0', borderRadius: '8px', fontSize: '12px', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                      itemStyle={{ color: '#0F172A' }}
                    />
                    <Bar dataKey="count" fill="#2563EB" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="mt-4 pt-3 border-t border-[#E2E8F0] flex items-center justify-between text-xs text-[#64748B]">
                <span>Total Entities Found: <strong className="text-[#0F172A] font-semibold">{data?.total_entities_detected}</strong></span>
                <Link to="/documents" className="text-blue-600 hover:text-blue-700 font-semibold flex items-center gap-1">
                  <span>Open My Documents</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          </div>

          {/* Bottom Row: Local Storage Breakdown & Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Storage Usage Widget */}
            <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                    <HardDrive className="w-4 h-4 text-blue-600" />
                    <span>Local Storage Allocation</span>
                  </h3>
                  <span className="text-xs font-semibold text-blue-600">
                    {data?.storage ? data.storage.total_size_mb.toFixed(1) : 0} MB
                  </span>
                </div>
                <p className="text-xs text-[#64748B] mb-4">
                  DataSentry keeps all files strictly inside your local computer directory at <code className="text-xs bg-slate-100 text-[#0F172A] px-1 py-0.5 rounded font-mono">DataSentryData/</code>.
                </p>

                {data?.storage?.breakdown && (
                  <div className="space-y-2 text-xs">
                    <div className="flex items-center justify-between py-1 border-b border-slate-100">
                      <span className="text-[#64748B]">Original Documents</span>
                      <span className="font-semibold text-[#0F172A]">
                        {data.storage.breakdown.originals.count} files ({(data.storage.breakdown.originals.size_bytes / (1024 * 1024)).toFixed(2)} MB)
                      </span>
                    </div>
                    <div className="flex items-center justify-between py-1 border-b border-slate-100">
                      <span className="text-[#64748B]">Redacted Outputs</span>
                      <span className="font-semibold text-emerald-600">
                        {data.storage.breakdown.redacted.count} files ({(data.storage.breakdown.redacted.size_bytes / (1024 * 1024)).toFixed(2)} MB)
                      </span>
                    </div>
                    <div className="flex items-center justify-between py-1 border-b border-slate-100">
                      <span className="text-[#64748B]">Audit Reports</span>
                      <span className="font-semibold text-[#0F172A]">
                        {data.storage.breakdown.reports.count} files ({(data.storage.breakdown.reports.size_bytes / (1024 * 1024)).toFixed(2)} MB)
                      </span>
                    </div>
                    <div className="flex items-center justify-between py-1">
                      <span className="text-[#64748B]">Temporary Cache</span>
                      <span className="font-semibold text-[#64748B]">
                        {data.storage.breakdown.temporary.count} files ({(data.storage.breakdown.temporary.size_bytes / (1024 * 1024)).toFixed(2)} MB)
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="pt-4 mt-4 border-t border-[#E2E8F0]">
                <Link
                  to="/settings"
                  className="text-xs text-blue-600 hover:text-blue-700 font-semibold flex items-center justify-between"
                >
                  <span>Manage Storage & Backups</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            {/* Security Audit Trail Activity Stream */}
            <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-xs lg:col-span-2 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-[#0F172A] flex items-center gap-2">
                  <Clock className="w-4 h-4 text-blue-600" />
                  <span>Recent Security & Forensic Events</span>
                </h3>
                <Link to="/history" className="text-xs text-blue-600 hover:text-blue-700 font-semibold flex items-center gap-1">
                  <span>View Full History</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              {activities.length === 0 ? (
                <p className="text-xs text-[#64748B] py-8 text-center">No security actions recorded yet.</p>
              ) : (
                <div className="divide-y divide-slate-100">
                  {activities.map((act) => (
                    <div key={act.id} className="py-2.5 flex items-center justify-between text-xs">
                      <div className="flex items-center gap-3">
                        <div className="w-7 h-7 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                        </div>
                        <div>
                          <span className="font-semibold text-[#0F172A] block">{act.action}</span>
                          <span className="text-[11px] text-[#64748B] font-mono">
                            {new Date(act.timestamp).toLocaleTimeString()} • {new Date(act.timestamp).toLocaleDateString()}
                          </span>
                        </div>
                      </div>
                      <span className="text-[11px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                        {act.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default DashboardPage;
