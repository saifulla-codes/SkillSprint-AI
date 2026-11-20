import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Flame, Sparkles, Award, Split, Info, LogOut, ChevronDown, CheckCircle2 } from 'lucide-react';

export default function Navbar({ onOpenExperimentModal }) {
  const { user, variant, logout } = useAuth();
  const [showDropdown, setShowDropdown] = useState(false);
  const [showVariantTooltip, setShowVariantTooltip] = useState(false);

  const isQuick = variant === 'quick_start';
  const profile = user?.profile || {};

  return (
    <header className="h-16 border-b border-white/10 bg-[#0B0F17]/80 backdrop-blur-md sticky top-0 z-30 px-6 flex items-center justify-between">
      {/* Left: Brand & Track */}
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-2.5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Sparkles className="w-4 h-4 text-white" />
          </div>
          <div>
            <span className="text-base font-semibold tracking-tight text-white">SkillSprint <span className="text-indigo-400">AI</span></span>
            <span className="ml-2 text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-white/5 border border-white/10 text-slate-400">v1.0</span>
          </div>
        </div>

        {profile.career_goal && (
          <div className="hidden md:flex items-center space-x-1.5 px-2.5 py-1 rounded-full bg-slate-900 border border-slate-800 text-xs text-slate-300">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
            <span className="font-medium text-slate-400">Track:</span>
            <span className="font-semibold text-slate-200">{profile.career_goal}</span>
          </div>
        )}
      </div>

      {/* Center: Live Flagsmith Experiment Variant Pill (Key for Judges) */}
      <div className="relative">
        <div 
          onClick={() => onOpenExperimentModal ? onOpenExperimentModal() : setShowVariantTooltip(!showVariantTooltip)}
          className="cursor-pointer group flex items-center space-x-2 px-3 py-1.5 rounded-lg bg-indigo-950/40 border border-indigo-500/30 hover:border-indigo-400/60 transition-all duration-200 shadow-sm shadow-indigo-500/10"
        >
          <Split className="w-3.5 h-3.5 text-indigo-400 group-hover:rotate-180 transition-transform duration-300" />
          <span className="text-xs font-medium text-slate-300">Flagsmith:</span>
          <span className={`text-xs font-semibold px-2 py-0.5 rounded ${
            isQuick 
              ? 'bg-amber-500/15 text-amber-300 border border-amber-500/30' 
              : 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
          }`}>
            {isQuick ? 'Variant A (Quick Start)' : 'Variant B (Guided Start)'}
          </span>
          <Info className="w-3.5 h-3.5 text-slate-400 hover:text-white" />
        </div>

        {/* Hover Explainer Tooltip */}
        {showVariantTooltip && (
          <div className="absolute top-12 left-1/2 -translate-x-1/2 w-80 p-3.5 rounded-xl bg-slate-900 border border-slate-700 shadow-2xl text-xs z-50 animate-in fade-in slide-in-from-top-1">
            <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-800">
              <span className="font-semibold text-white flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                Live Flagsmith Multivariate Split
              </span>
              <span className="text-[10px] font-mono text-slate-400">Track 01</span>
            </div>
            <p className="text-slate-300 leading-relaxed mb-2">
              Assigned via identity-hashed multivariate evaluation from your local Flagsmith project (<code className="text-indigo-300">SkillSprint AI</code>).
            </p>
            <div className="text-[11px] text-slate-400 bg-slate-950/70 p-2 rounded-lg border border-slate-800/80">
              <strong className="text-slate-200">Current Assignment:</strong> {isQuick ? 'Variant A: Low-friction 1-click start' : 'Variant B: Calibrated 3-step diagnostic assessment'}
            </div>
          </div>
        )}
      </div>

      {/* Right: Streak, Points, User Profile */}
      <div className="flex items-center space-x-3">
        {/* Streak Flame */}
        <div className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-300">
          <Flame className="w-4 h-4 text-amber-400 fill-amber-400/30 animate-bounce" />
          <span className="text-xs font-bold font-mono">{profile.streak_count || 0}</span>
          <span className="text-[10px] text-amber-400/80 font-medium hidden sm:inline">DAYS</span>
        </div>

        {/* Total Points */}
        <div className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-300">
          <Award className="w-4 h-4 text-indigo-400" />
          <span className="text-xs font-bold font-mono">{profile.total_points || 0}</span>
          <span className="text-[10px] text-indigo-400/80 font-medium hidden sm:inline">PTS</span>
        </div>

        {/* User Menu */}
        <div className="relative">
          <button 
            onClick={() => setShowDropdown(!showDropdown)}
            className="flex items-center space-x-2 pl-2 pr-1 py-1 rounded-lg hover:bg-white/5 border border-transparent hover:border-white/10 transition-colors"
          >
            <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white shadow-inner">
              {profile.display_name ? profile.display_name[0].toUpperCase() : 'S'}
            </div>
            <span className="text-xs font-medium text-slate-200 hidden md:inline">{profile.display_name || user?.email?.split('@')[0]}</span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </button>

          {showDropdown && (
            <div className="absolute right-0 top-10 w-48 py-1.5 rounded-xl bg-slate-900 border border-slate-800 shadow-xl z-50 text-xs">
              <div className="px-3 py-2 border-b border-slate-800 text-slate-400">
                <p className="font-semibold text-slate-200 truncate">{profile.display_name}</p>
                <p className="text-[10px] text-slate-400 truncate">{user?.email}</p>
              </div>
              <button 
                onClick={logout}
                className="w-full text-left px-3 py-2 text-rose-400 hover:bg-rose-500/10 flex items-center space-x-2 transition-colors"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span>Sign Out</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
