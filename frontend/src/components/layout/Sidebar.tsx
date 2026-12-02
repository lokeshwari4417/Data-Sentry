import React, { useEffect, useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { 
  Shield, 
  LayoutDashboard, 
  UploadCloud, 
  FolderArchive, 
  ShieldAlert, 
  FileText, 
  History, 
  Settings, 
  HardDrive, 
  CheckCircle2, 
  ChevronLeft, 
  ChevronRight, 
  X 
} from 'lucide-react';
import api from '../../services/api';

interface SidebarProps {
  mobileOpen?: boolean;
  onClose?: () => void;
  collapsed?: boolean;
  onToggleCollapse?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ 
  mobileOpen, 
  onClose,
  collapsed = false,
  onToggleCollapse
}) => {
  const location = useLocation();
  const [storageInfo, setStorageInfo] = useState<{ total_size_mb: number; total_files: number }>({
    total_size_mb: 0,
    total_files: 0,
  });

  useEffect(() => {
    let isMounted = true;
    const fetchStorage = async () => {
      try {
        const res = await api.get('/settings/storage');
        if (isMounted && res.data) {
          setStorageInfo({
            total_size_mb: res.data.total_size_mb || 0,
            total_files: res.data.total_files || 0,
          });
        }
      } catch {
        // Soft fallback
      }
    };
    fetchStorage();
    const interval = setInterval(fetchStorage, 15000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [location.pathname]);

  const navItems = [
    { label: 'Overview', path: '/dashboard', icon: LayoutDashboard },
    { label: 'Scan Document', path: '/upload', icon: UploadCloud },
    { label: 'My Documents', path: '/documents', icon: FolderArchive },
    { label: 'Redaction History', path: '/history', icon: History },
    { label: 'Reports', path: '/reports', icon: FileText },
    { label: 'Storage Manager', path: '/storage', icon: HardDrive },
    { label: 'Settings', path: '/settings', icon: Settings },
  ];

  return (
    <>
      {/* Mobile Backdrop Overlay */}
      {mobileOpen && (
        <div 
          onClick={onClose}
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-40 md:hidden transition-opacity"
        />
      )}

      <aside 
        className={`bg-white border-r border-[#E2E8F0] flex flex-col h-screen fixed left-0 top-0 z-50 select-none transition-all duration-200 ease-in-out shadow-sm ${
          collapsed ? 'w-20' : 'w-64'
        } ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
        }`}
      >
        {/* Brand Header */}
        <div className="h-16 flex items-center justify-between px-4 border-b border-[#E2E8F0]">
          <NavLink to="/dashboard" onClick={onClose} className="flex items-center gap-3 overflow-hidden">
            <div className="w-9 h-9 rounded-xl bg-blue-600 flex items-center justify-center shadow-md shadow-blue-500/20 shrink-0">
              <Shield className="w-5 h-5 text-white" />
            </div>
            {!collapsed && (
              <div className="truncate">
                <span className="font-bold text-lg text-[#0F172A] tracking-tight flex items-center gap-1">
                  Data<span className="text-blue-600">Sentry</span>
                </span>
                <p className="text-[10px] text-[#64748B] font-medium tracking-wide uppercase">Privacy Platform</p>
              </div>
            )}
          </NavLink>

          {/* Desktop collapse toggle & mobile close */}
          <div className="flex items-center">
            {onToggleCollapse && (
              <button
                onClick={onToggleCollapse}
                className="hidden md:flex p-1.5 text-[#64748B] hover:text-[#0F172A] hover:bg-[#F1F5F9] rounded-lg transition-colors"
                title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
              >
                {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
              </button>
            )}
            {onClose && (
              <button
                onClick={onClose}
                className="p-1.5 text-[#64748B] hover:text-[#0F172A] md:hidden rounded-lg hover:bg-[#F1F5F9]"
              >
                <X className="w-5 h-5" />
              </button>
            )}
          </div>
        </div>

        {/* Navigation links */}
        <div className="flex-1 py-5 px-3 space-y-1 overflow-y-auto">
          {!collapsed && (
            <p className="px-3 text-[11px] font-semibold tracking-wider text-[#64748B] uppercase mb-2">
              Menu
            </p>
          )}
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onClose}
                title={collapsed ? item.label : undefined}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-blue-50 text-blue-600 font-semibold shadow-xs'
                      : 'text-[#64748B] hover:text-[#0F172A] hover:bg-slate-50'
                  } ${collapsed ? 'justify-center px-0' : ''}`
                }
              >
                <Icon className={`w-5 h-5 shrink-0 ${location.pathname === item.path ? 'text-blue-600' : 'text-[#64748B]'}`} />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </NavLink>
            );
          })}
        </div>

        {/* Bottom Sidebar: Local Storage & Status */}
        <div className="p-3 border-t border-[#E2E8F0] bg-[#F8FAFC]">
          {!collapsed ? (
            <div className="space-y-2">
              {/* Storage breakdown card */}
              <NavLink 
                to="/storage"
                onClick={onClose}
                className="block p-3 rounded-xl bg-white border border-[#E2E8F0] shadow-2xs hover:border-blue-300 hover:shadow-xs transition-all group"
              >
                <div className="flex items-center justify-between text-xs text-[#64748B] mb-1.5">
                  <span className="flex items-center gap-1.5 font-medium text-[#0F172A] group-hover:text-blue-600 transition-colors">
                    <HardDrive className="w-3.5 h-3.5 text-blue-600" />
                    Local Vault
                  </span>
                  <span className="font-semibold text-blue-600">
                    {storageInfo.total_size_mb.toFixed(1)} MB
                  </span>
                </div>
                <div className="w-full bg-[#E2E8F0] rounded-full h-1.5 overflow-hidden">
                  <div 
                    className="bg-blue-600 h-1.5 rounded-full" 
                    style={{ width: `${Math.min(100, Math.max(5, (storageInfo.total_size_mb / 500) * 100))}%` }}
                  />
                </div>
                <p className="text-[11px] text-[#64748B] mt-1.5 flex justify-between">
                  <span>{storageInfo.total_files} file{storageInfo.total_files === 1 ? '' : 's'} stored</span>
                  <span className="text-emerald-600 font-medium">Manage &gt;</span>
                </p>
              </NavLink>

              {/* Version & Status */}
              <div className="flex items-center justify-between px-1 text-[11px] text-[#64748B]">
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                  <span className="font-medium text-[#0F172A]">Operational</span>
                </span>
                <span className="font-mono text-[#94A3B8]">v1.0.0</span>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-2 py-1" title={`Storage: ${storageInfo.total_size_mb.toFixed(1)} MB (${storageInfo.total_files} files)`}>
              <HardDrive className="w-4 h-4 text-blue-600" />
              <span className="text-[10px] font-mono font-medium text-[#64748B]">{storageInfo.total_size_mb.toFixed(0)}M</span>
            </div>
          )}
        </div>
      </aside>
    </>
  );
};

export default Sidebar;
