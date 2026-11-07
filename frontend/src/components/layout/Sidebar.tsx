import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  UploadCloud,
  Database,
  Bot,
  BarChart3,
  AlertTriangle,
  ShieldCheck,
  Code2,
  History,
  Settings,
  ChevronLeft,
  ChevronRight,
  Sparkles,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

interface SidebarProps {
  isCollapsed: boolean;
  onToggle: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isCollapsed, onToggle }) => {
  const { user } = useAuth();

  const navItems = [
    { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/upload', label: 'New Analysis', icon: UploadCloud, highlight: true },
    { to: '/datasets', label: 'My Datasets', icon: Database },
    { to: '/analyst', label: 'AI Analyst', icon: Bot, badge: 'AI' },
    { to: '/visualizations', label: 'Visualizations', icon: BarChart3 },
    { to: '/anomaly', label: 'Anomaly Detection', icon: AlertTriangle },
    { to: '/quality', label: 'Data Quality', icon: ShieldCheck },
    { to: '/sql', label: 'SQL Workspace', icon: Code2 },
    { to: '/history', label: 'Analysis History', icon: History },
    { to: '/settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside
      className={`fixed top-0 left-0 h-screen bg-navy text-ivory flex flex-col transition-all duration-300 z-40 border-r border-navy/40 shadow-xl ${
        isCollapsed ? 'w-[72px]' : 'w-[250px]'
      }`}
    >
      {/* Brand Header */}
      <div className="h-16 flex items-center justify-between px-4 border-b border-white/10">
        {!isCollapsed ? (
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-8 h-8 rounded-lg bg-coral flex items-center justify-center text-white font-bold shadow-md shadow-coral/30 flex-shrink-0">
              <Sparkles className="w-4 h-4" />
            </div>
            <div className="flex flex-col">
              <span className="font-bold tracking-tight text-base text-white">
                INSIGHT <span className="text-coral">AI</span>
              </span>
              <span className="text-[10px] text-ivory/60 tracking-wider uppercase font-medium">
                Your data, understood
              </span>
            </div>
          </div>
        ) : (
          <div className="w-full flex justify-center">
            <div className="w-8 h-8 rounded-lg bg-coral flex items-center justify-center text-white font-bold shadow-md shadow-coral/30">
              <Sparkles className="w-4 h-4" />
            </div>
          </div>
        )}
      </div>

      {/* Nav List */}
      <nav className="flex-1 py-4 px-2 space-y-1 overflow-y-auto overflow-x-hidden">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all group relative ${
                  isActive
                    ? 'bg-white/15 text-white font-semibold shadow-inner'
                    : 'text-ivory/70 hover:text-white hover:bg-white/5'
                }`
              }
              title={isCollapsed ? item.label : undefined}
            >
              <Icon
                className={`w-5 h-5 flex-shrink-0 transition-colors ${
                  item.highlight ? 'text-coral' : 'text-ivory/80 group-hover:text-white'
                }`}
              />
              {!isCollapsed && (
                <span className="truncate flex-1">{item.label}</span>
              )}
              {!isCollapsed && item.badge && (
                <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-purple/40 text-purple-200 border border-purple/40">
                  {item.badge}
                </span>
              )}
              {/* Collapsed Tooltip Indicator */}
              {isCollapsed && (
                <div className="absolute left-full ml-2 px-2.5 py-1 bg-navy border border-white/20 text-white text-xs rounded-md shadow-lg opacity-0 pointer-events-none group-hover:opacity-100 transition-opacity whitespace-nowrap z-50">
                  {item.label}
                </div>
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* Footer / Toggle & User */}
      <div className="p-3 border-t border-white/10 flex items-center justify-between">
        {!isCollapsed ? (
          <div className="text-[11px] text-ivory/60 px-2 truncate flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-forest animate-pulse" />
            <span className="truncate">{user ? user.email : 'Authenticated'}</span>
          </div>
        ) : null}
        <button
          onClick={onToggle}
          className="p-1.5 rounded-lg text-ivory/60 hover:text-white hover:bg-white/10 transition-colors mx-auto"
          aria-label={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {isCollapsed ? <ChevronRight className="w-5 h-5" /> : <ChevronLeft className="w-5 h-5" />}
        </button>
      </div>
    </aside>
  );
};
