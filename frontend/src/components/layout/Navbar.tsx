import React from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { 
  ShieldCheck, 
  Menu, 
  UploadCloud, 
  Settings, 
  FolderArchive, 
  ChevronRight,
  HardDrive
} from 'lucide-react';

interface NavbarProps {
  onToggleMobileMenu?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ onToggleMobileMenu }) => {
  const location = useLocation();
  const navigate = useNavigate();

  // Page titles and breadcrumb labels
  const getPageTitle = () => {
    const path = location.pathname;
    if (path === '/' || path === '/dashboard') return { title: 'Overview', breadcrumb: 'Dashboard' };
    if (path === '/upload') return { title: 'Scan Document', breadcrumb: 'Document Scanner' };
    if (path === '/documents') return { title: 'My Documents', breadcrumb: 'Vault' };
    if (path.includes('/redact')) return { title: 'Redaction Workspace', breadcrumb: 'Documents / Redact' };
    if (path.includes('/verification')) return { title: 'Forensic Verification', breadcrumb: 'Documents / Verify' };
    if (path.startsWith('/documents/')) return { title: 'Risk Analysis', breadcrumb: 'Documents / Analysis' };
    if (path === '/reports') return { title: 'Compliance Reports', breadcrumb: 'Reports' };
    if (path === '/history' || path === '/audit') return { title: 'Redaction History', breadcrumb: 'Audit Trail' };
    if (path === '/settings') return { title: 'Settings', breadcrumb: 'Vault Configuration' };
    return { title: 'DataSentry', breadcrumb: 'Platform' };
  };

  const { title, breadcrumb } = getPageTitle();

  return (
    <header className="h-16 bg-white border-b border-[#E2E8F0] fixed top-0 right-0 left-0 md:left-64 z-20 px-4 sm:px-6 flex items-center justify-between transition-all duration-200">
      {/* Left: Mobile hamburger & Page Title / Breadcrumbs */}
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleMobileMenu}
          className="p-2 -ml-2 text-[#64748B] hover:text-[#0F172A] md:hidden rounded-lg hover:bg-slate-100 transition-colors"
          aria-label="Toggle navigation menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex flex-col">
          <div className="flex items-center gap-1.5 text-[11px] text-[#64748B] font-medium">
            <span>DataSentry</span>
            <ChevronRight className="w-3 h-3 text-slate-400" />
            <span className="text-blue-600 font-semibold">{breadcrumb}</span>
          </div>
          <h1 className="text-base sm:text-lg font-bold text-[#0F172A] tracking-tight leading-none mt-0.5">
            {title}
          </h1>
        </div>
      </div>

      {/* Right: Storage Status Badge & Quick Scan CTA */}
      <div className="flex items-center gap-3">
        {/* On-Device Privacy Badge */}
        <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-xs font-medium">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-600"></span>
          </span>
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
          <span>Local Vault Active</span>
        </div>

        {/* Quick Scan Primary Action */}
        <button
          onClick={() => navigate('/upload')}
          className="inline-flex items-center gap-2 px-3.5 py-1.5 sm:px-4 sm:py-2 text-xs sm:text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 active:bg-blue-800 rounded-xl shadow-xs transition-colors"
        >
          <UploadCloud className="w-4 h-4" />
          <span className="hidden xs:inline">Scan Document</span>
          <span className="xs:hidden">Scan</span>
        </button>

        {/* Quick Settings Shortcut */}
        <Link
          to="/settings"
          className="p-2 text-[#64748B] hover:text-[#0F172A] hover:bg-slate-100 rounded-xl transition-colors"
          title="Vault Settings"
        >
          <Settings className="w-4 h-4" />
        </Link>
      </div>
    </header>
  );
};

export default Navbar;
