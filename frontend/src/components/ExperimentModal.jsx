import React from 'react';
import { X, Split, CheckCircle2, ArrowRight, Server, ShieldCheck, BarChart3 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function ExperimentModal({ isOpen, onClose, onNavigateToHub }) {
  const { user, variant } = useAuth();
  if (!isOpen) return null;

  const isQuick = variant === 'quick_start';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-in fade-in duration-200">
      <div 
        className="w-full max-w-lg rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl p-6 sm:p-8 relative text-xs"
        onClick={(e) => e.stopPropagation()}
      >
        <button 
          onClick={onClose}
          className="absolute top-5 right-5 text-slate-400 hover:text-white p-1 rounded-lg hover:bg-white/5 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Header */}
        <div className="flex items-center space-x-2.5 mb-2">
          <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Split className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white tracking-tight">Flagsmith Experiment Telemetry</h2>
            <span className="text-[10px] font-mono text-indigo-400">Toggle Wars 2026 — Track 01</span>
          </div>
        </div>

        <p className="text-slate-300 leading-relaxed mb-4">
          SkillSprint AI uses self-hosted Flagsmith multivariate feature flags to test two distinct onboarding methodologies with real students.
        </p>

        {/* Allocation Status Card */}
        <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 mb-4">
          <div className="flex items-center justify-between">
            <span className="text-slate-400 font-medium">Your Assigned Variant:</span>
            <span className={`font-mono font-bold px-2 py-0.5 rounded text-[11px] ${
              isQuick 
                ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' 
                : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
            }`}>
              {isQuick ? 'Variant A (Quick Start)' : 'Variant B (Guided Start)'}
            </span>
          </div>

          <div className="flex items-center justify-between font-mono text-[11px]">
            <span className="text-slate-500">Flagsmith Identity:</span>
            <span className="text-slate-300">user_{user?.id}</span>
          </div>

          <div className="flex items-center justify-between font-mono text-[11px]">
            <span className="text-slate-500">Feature Flag Name:</span>
            <span className="text-indigo-300">onboarding_flow_experiment</span>
          </div>

          <div className="flex items-center justify-between font-mono text-[11px]">
            <span className="text-slate-500">Flagsmith Server:</span>
            <span className="text-emerald-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
              localhost:8000 (Active)
            </span>
          </div>
        </div>

        {/* Hypothesis Breakdown */}
        <div className="p-3.5 rounded-xl bg-slate-900 border border-slate-800/80 space-y-1.5 mb-5 text-[11px]">
          <span className="font-semibold text-slate-200 block">Core Research Question:</span>
          <p className="text-slate-400 leading-relaxed">
            Does a 1-click quick start maximize momentum, or does a 3-question diagnostic create psychological buy-in that drives significantly higher <strong className="text-slate-200">first task completion</strong>?
          </p>
        </div>

        {/* Footer Actions */}
        <div className="flex items-center justify-end space-x-3 pt-3 border-t border-slate-800">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium transition-colors"
          >
            Close
          </button>
          <button
            onClick={() => {
              onClose();
              if (onNavigateToHub) onNavigateToHub();
            }}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/20 flex items-center space-x-1.5 transition-colors"
          >
            <BarChart3 className="w-3.5 h-3.5" />
            <span>Open Experiment Hub</span>
          </button>
        </div>
      </div>
    </div>
  );
}
