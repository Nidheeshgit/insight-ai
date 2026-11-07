import React, { useState } from 'react';
import { useDatasetStore } from '../../store/datasetStore';
import { useAuth } from '../../context/AuthContext';
import { Database, Plus, ChevronDown, LogOut, User as UserIcon, Settings } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

export const Header: React.FC = () => {
  const { datasets, activeDataset, setActiveDataset } = useDatasetStore();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [showDropdown, setShowDropdown] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  const getInitials = (name?: string) => {
    if (!name) return 'U';
    const parts = name.trim().split(' ');
    if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
    return name.slice(0, 2).toUpperCase();
  };

  return (
    <header className="h-16 bg-white/80 backdrop-blur-md border-b border-beige px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-4">
        {/* Dataset Switcher */}
        {datasets.length > 0 ? (
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-navy/50 uppercase tracking-wider hidden sm:inline">
              Active Dataset:
            </span>
            <div className="relative group">
              <select
                value={activeDataset?.dataset_id || ''}
                onChange={(e) => {
                  const ds = datasets.find((d) => d.dataset_id === e.target.value);
                  if (ds) setActiveDataset(ds);
                }}
                className="appearance-none bg-beige/40 hover:bg-beige/60 border border-beige/80 text-navy text-xs font-semibold rounded-lg pl-3 pr-8 py-1.5 focus:outline-none focus:ring-2 focus:ring-navy/20 cursor-pointer transition-colors max-w-[220px] truncate"
              >
                {datasets.map((d) => (
                  <option key={d.dataset_id} value={d.dataset_id}>
                    {d.filename} ({d.rows.toLocaleString()} rows)
                  </option>
                ))}
              </select>
              <ChevronDown className="w-3.5 h-3.5 text-navy/50 absolute right-2.5 top-2 pointer-events-none" />
            </div>
          </div>
        ) : (
          <div className="text-xs text-navy/50 flex items-center gap-1.5">
            <Database className="w-3.5 h-3.5" />
            <span>No datasets loaded</span>
          </div>
        )}
      </div>

      {/* Right Actions: Upload & User Profile */}
      <div className="flex items-center gap-3">
        <Link
          to="/upload"
          className="btn-coral text-xs flex items-center gap-1.5 py-1.5 px-3 rounded-lg shadow-sm font-medium"
        >
          <Plus className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Upload Dataset</span>
        </Link>

        {/* User Profile Dropdown */}
        {user ? (
          <div className="relative">
            <button
              onClick={() => setShowDropdown(!showDropdown)}
              className="flex items-center gap-2 p-1.5 rounded-xl hover:bg-beige/40 transition-colors focus:outline-none"
            >
              {user.profile_picture ? (
                <img
                  src={user.profile_picture}
                  alt={user.full_name}
                  className="w-8 h-8 rounded-full border border-beige object-cover"
                />
              ) : (
                <div className="w-8 h-8 rounded-full bg-navy text-ivory flex items-center justify-center font-bold text-xs border border-beige/60 shadow-sm">
                  {getInitials(user.full_name)}
                </div>
              )}
              <div className="hidden md:flex flex-col text-left">
                <span className="text-xs font-semibold text-navy leading-none truncate max-w-[120px]">
                  {user.full_name}
                </span>
                <span className="text-[10px] text-navy/40 truncate max-w-[120px] mt-0.5">
                  {user.email}
                </span>
              </div>
              <ChevronDown className="w-3 h-3 text-navy/40" />
            </button>

            {/* Dropdown Menu */}
            {showDropdown && (
              <>
                <div
                  className="fixed inset-0 z-40"
                  onClick={() => setShowDropdown(false)}
                />
                <div className="absolute right-0 mt-2 w-56 bg-white border border-beige rounded-2xl shadow-card-lg p-2 z-50 animate-fade-in space-y-1">
                  <div className="px-3 py-2 border-b border-beige/60">
                    <div className="font-semibold text-xs text-navy truncate">
                      {user.full_name}
                    </div>
                    <div className="text-[11px] text-navy/50 truncate">
                      {user.email}
                    </div>
                  </div>

                  <Link
                    to="/settings"
                    onClick={() => setShowDropdown(false)}
                    className="flex items-center gap-2 px-3 py-2 text-xs text-navy/80 hover:text-navy hover:bg-beige/20 rounded-lg transition-colors"
                  >
                    <Settings className="w-4 h-4 text-navy/50" />
                    <span>Account Settings</span>
                  </Link>

                  <button
                    onClick={() => {
                      setShowDropdown(false);
                      handleLogout();
                    }}
                    className="w-full flex items-center gap-2 px-3 py-2 text-xs text-coral hover:bg-coral/10 rounded-lg transition-colors font-medium text-left"
                  >
                    <LogOut className="w-4 h-4" />
                    <span>Sign Out</span>
                  </button>
                </div>
              </>
            )}
          </div>
        ) : (
          <Link to="/login" className="btn-primary text-xs py-1.5 px-3">
            Sign In
          </Link>
        )}
      </div>
    </header>
  );
};
