import React, { useState, useEffect } from 'react';
import {
  X,
  Sparkles,
  Brain,
  AlertCircle,
  CheckCircle2,
  Clock,
  ArrowRight,
  ShieldCheck,
  Target,
  Zap,
  RefreshCw
} from 'lucide-react';
import { api } from '../api/client';

export default function SkillGapModal({ isOpen, onClose, onNavigateToTasks }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSkillGap = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getSkillGapAnalysis();
      setData(res);
    } catch (err) {
      console.error("Skill gap analysis failed:", err);
      setError(err.message || "Failed to load skill gap diagnostic. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchSkillGap();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const getStatusBadge = (status) => {
    switch (status) {
      case 'proficient':
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
            <span>Proficient</span>
          </span>
        );
      case 'in_progress':
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-500/20 text-blue-300 border border-blue-500/30">
            <Clock className="w-3 h-3 text-blue-400" />
            <span>In Progress</span>
          </span>
        );
      case 'gap':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30">
            <AlertCircle className="w-3 h-3 text-amber-400" />
            <span>Identified Gap</span>
          </span>
        );
    }
  };

  const getProgressBarColor = (status) => {
    switch (status) {
      case 'proficient':
        return 'bg-emerald-500';
      case 'in_progress':
        return 'bg-blue-500';
      case 'gap':
      default:
        return 'bg-amber-500/80';
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-in fade-in duration-200">
      <div
        className="w-full max-w-3xl max-h-[90vh] rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl flex flex-col relative text-xs overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="p-6 pb-4 border-b border-white/5 flex items-start justify-between gap-4 bg-slate-900/95 sticky top-0 z-10">
          <div className="space-y-1">
            <div className="flex items-center space-x-2">
              <div className="p-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                <Brain className="w-4 h-4" />
              </div>
              <h2 className="text-base font-bold text-white tracking-tight">
                AI Skill Gap & Career Readiness Matrix
              </h2>
            </div>
            <p className="text-[11px] text-slate-400 leading-tight">
              Real-time diagnostic synthesized from your syllabus milestones, verified code submissions, and career benchmarks.
            </p>
            {data && (
              <div className="flex flex-wrap items-center gap-2 pt-1 font-mono text-[10px]">
                <span className="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 border border-indigo-500/20 font-sans">
                  {data.career_goal} Track
                </span>
                <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 font-sans">
                  {data.experience_level} Level
                </span>
                <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1 font-sans">
                  <Sparkles className="w-3 h-3" />
                  {data.source === 'gemini-2.5-flash' ? 'Google Gemini 2.5 Flash' : 'Curated Diagnostic Engine'}
                </span>
              </div>
            )}
          </div>

          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-white/5 transition-colors shrink-0"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Scrollable Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 flex-1">
          {loading && (
            <div className="py-16 flex flex-col items-center justify-center space-y-4 text-center">
              <div className="relative">
                <div className="w-10 h-10 border-2 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin"></div>
                <div className="absolute inset-0 flex items-center justify-center text-indigo-400">
                  <Sparkles className="w-4 h-4 animate-pulse" />
                </div>
              </div>
              <div className="space-y-1">
                <p className="text-xs font-semibold text-white">Synthesizing Engineering Diagnostic...</p>
                <p className="text-[11px] text-slate-400 max-w-sm">
                  Analyzing completed roadmap stages, code validation timestamps, and industry curriculum benchmarks.
                </p>
              </div>
            </div>
          )}

          {error && !loading && (
            <div className="p-6 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 space-y-3">
              <div className="flex items-center space-x-2">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
                <span className="font-semibold text-xs text-white">Diagnostic Engine Unavailable</span>
              </div>
              <p className="text-[11px] leading-relaxed text-slate-300">{error}</p>
              <button
                onClick={fetchSkillGap}
                className="px-3.5 py-1.5 rounded-lg bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 text-xs font-semibold flex items-center space-x-1.5 transition-colors"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                <span>Retry Diagnostic</span>
              </button>
            </div>
          )}

          {data && !loading && (
            <>
              {/* Executive Summary Card */}
              <div className="p-4 rounded-xl bg-gradient-to-r from-slate-900 via-indigo-950/20 to-slate-900 border border-indigo-500/20 relative overflow-hidden">
                <div className="flex items-start space-x-3">
                  <div className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 shrink-0">
                    <Target className="w-4 h-4" />
                  </div>
                  <div>
                    <h3 className="text-xs font-bold text-white mb-1">Executive Learning Assessment</h3>
                    <p className="text-[11px] text-slate-300 leading-relaxed">
                      {data.summary}
                    </p>
                  </div>
                </div>
              </div>

              {/* Primary Focus Gap Banner */}
              {data.primary_focus_gap && (
                <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono uppercase tracking-wider text-amber-400 font-bold flex items-center gap-1.5">
                      <Zap className="w-3.5 h-3.5 text-amber-400" />
                      Priority Growth Opportunity
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">
                      {data.primary_focus_gap.urgency} Urgency
                    </span>
                  </div>
                  <h4 className="text-xs font-bold text-white">
                    {data.primary_focus_gap.topic}
                  </h4>
                  <p className="text-[11px] text-slate-300 leading-relaxed">
                    {data.primary_focus_gap.rationale}
                  </p>
                </div>
              )}

              {/* Competencies Diagnostic Matrix */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="text-xs font-bold text-white uppercase tracking-wider text-slate-300">
                    Curriculum Competencies Calibration
                  </h3>
                  <span className="text-[10px] font-mono text-slate-500">
                    Syllabus Milestones Coverage
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {data.competencies?.map((comp, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2.5 flex flex-col justify-between"
                    >
                      <div className="space-y-1.5">
                        <div className="flex items-start justify-between gap-2">
                          <span className="font-semibold text-white text-xs leading-snug">
                            {comp.name}
                          </span>
                          {getStatusBadge(comp.status)}
                        </div>

                        {/* Progress Bar */}
                        <div className="space-y-1">
                          <div className="flex justify-between text-[10px] font-mono text-slate-400">
                            <span>Demonstrated Mastery</span>
                            <span>{comp.coverage_percentage}%</span>
                          </div>
                          <div className="w-full bg-slate-800/80 h-1.5 rounded-full overflow-hidden">
                            <div
                              className={`h-full rounded-full transition-all duration-700 ${getProgressBarColor(comp.status)}`}
                              style={{ width: `${comp.coverage_percentage}%` }}
                            ></div>
                          </div>
                        </div>
                      </div>

                      <p className="text-[10px] text-slate-400 leading-normal border-t border-slate-800/80 pt-2">
                        <strong className="text-slate-300">Telemetry:</strong> {comp.evidence}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Recommended Action Sprints */}
              {data.recommended_actions?.length > 0 && (
                <div className="space-y-3">
                  <h3 className="text-xs font-bold text-white uppercase tracking-wider text-slate-300">
                    Targeted Sprints to Close Gaps
                  </h3>

                  <div className="space-y-2">
                    {data.recommended_actions.map((act, idx) => (
                      <div
                        key={idx}
                        className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:border-slate-700 transition-colors"
                      >
                        <div className="space-y-1">
                          <div className="flex items-center space-x-2">
                            <span className="text-xs font-semibold text-white">
                              {act.title}
                            </span>
                            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 border border-indigo-500/20">
                              ~{act.estimated_minutes} mins
                            </span>
                          </div>
                          <p className="text-[11px] text-slate-400">
                            {act.description}
                          </p>
                        </div>

                        {act.action_type === 'coding_task' && onNavigateToTasks && (
                          <button
                            onClick={() => {
                              onClose();
                              onNavigateToTasks();
                            }}
                            className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 flex items-center space-x-1.5 transition-all shrink-0 self-start sm:self-auto"
                          >
                            <span>Solve in Arena</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Advisory Disclaimer Notice */}
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-[10px] text-slate-500 flex items-start space-x-2.5">
                <ShieldCheck className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                <p className="leading-relaxed">
                  <strong className="text-slate-400">Advisory Guidance Notice:</strong> {data.disclaimer}
                </p>
              </div>
            </>
          )}
        </div>

        {/* Modal Footer */}
        <div className="p-4 px-6 border-t border-slate-800 bg-slate-900/95 flex items-center justify-between">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium transition-colors"
          >
            Close
          </button>

          {onNavigateToTasks && (
            <button
              onClick={() => {
                onClose();
                onNavigateToTasks();
              }}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/20 flex items-center space-x-1.5 transition-colors"
            >
              <span>Launch Coding Arena</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
