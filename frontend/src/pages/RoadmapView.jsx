import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { Map, CheckCircle2, ArrowRight } from 'lucide-react';

export default function RoadmapView({ onStartChallenge }) {
  const { refreshUser, updateUserProfile } = useAuth();
  const [roadmap, setRoadmap] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSwitching, setIsSwitching] = useState(false);

  const loadRoadmap = async () => {
    try {
      const res = await api.getRoadmap();
      setRoadmap(res.roadmap);
    } catch (err) {
      console.error("Roadmap fetch error:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadRoadmap();
  }, []);

  const handleSwitchTrack = async (goal) => {
    setIsSwitching(true);
    try {
      const res = await api.switchTrack({ career_goal: goal });
      setRoadmap(res.roadmap);
      if (updateUserProfile) {
        updateUserProfile({ career_goal: goal });
      }
      if (refreshUser) {
        refreshUser().catch(console.error);
      }
    } catch (err) {
      console.error("Track switch error:", err);
    } finally {
      setIsSwitching(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        <div className="flex items-center space-x-2 text-xs">
          <div className="w-4 h-4 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
          <span>Loading roadmap syllabus...</span>
        </div>
      </div>
    );
  }

  const tracks = ["AI/ML", "Data Science", "Web Development", "Python Development"];

  return (
    <div className="flex-1 p-6 sm:p-8 overflow-y-auto space-y-6 max-w-5xl mx-auto w-full">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-white/5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Map className="w-6 h-6 text-emerald-400" />
            <span>Structured Engineering Roadmap</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Progress through core conceptual foundations and production systems.
          </p>
        </div>

        {/* Track Switcher */}
        <div className="flex items-center space-x-2">
          <span className="text-xs text-slate-400">Switch:</span>
          <select
            value={roadmap?.career_goal || 'AI/ML'}
            onChange={(e) => handleSwitchTrack(e.target.value)}
            disabled={isSwitching}
            className="bg-slate-900 border border-slate-800 rounded-lg text-xs font-semibold text-white px-3 py-1.5 focus:border-indigo-500 focus:outline-none"
          >
            {tracks.map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Progress Card */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-900 to-indigo-950/40 border border-slate-800 space-y-3">
        <div className="flex items-center justify-between text-xs">
          <span className="font-semibold text-white">{roadmap?.title}</span>
          <span className="font-mono text-emerald-400 font-bold">{roadmap?.progress_percentage || 0}% Completed</span>
        </div>
        <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
          <div 
            className="bg-gradient-to-r from-emerald-500 to-teal-400 h-full rounded-full transition-all duration-500"
            style={{ width: `${roadmap?.progress_percentage || 0}%` }}
          ></div>
        </div>
        <p className="text-[11px] text-slate-400 leading-relaxed">
          {roadmap?.description}
        </p>
      </div>

      {/* Milestone Stages Stepper */}
      <div className="space-y-4">
        {roadmap?.milestones?.map((m, idx) => {
          const isCurrent = idx === 0 && !m.is_completed;
          return (
            <div 
              key={m.id}
              className={`p-6 rounded-2xl border transition-all duration-200 ${
                m.is_completed
                  ? 'bg-slate-900/60 border-emerald-500/30'
                  : isCurrent
                  ? 'bg-slate-900 border-indigo-500/50 shadow-xl shadow-indigo-500/5 ring-1 ring-indigo-500/20'
                  : 'bg-slate-950/60 border-slate-800/80 text-slate-400'
              }`}
            >
              <div className="flex items-start justify-between gap-4 mb-3">
                <div className="flex items-start space-x-3.5">
                  <div className={`w-8 h-8 rounded-xl flex items-center justify-center font-bold text-xs font-mono shrink-0 ${
                    m.is_completed
                      ? 'bg-emerald-500 text-white'
                      : isCurrent
                      ? 'bg-indigo-600 text-white shadow-md'
                      : 'bg-slate-800 text-slate-400'
                  }`}>
                    {m.is_completed ? <CheckCircle2 className="w-4 h-4" /> : m.stage_number}
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="text-[10px] font-mono uppercase text-slate-500">STAGE {m.stage_number}</span>
                      {isCurrent && (
                        <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                          Active Sprint
                        </span>
                      )}
                    </div>
                    <h3 className={`text-base font-bold ${m.is_completed ? 'text-emerald-300' : 'text-white'}`}>
                      {m.title}
                    </h3>
                  </div>
                </div>

                {isCurrent && onStartChallenge && (
                  <button
                    onClick={onStartChallenge}
                    className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold flex items-center space-x-1.5 shrink-0 transition-all hover:scale-105"
                  >
                    <span>Practice Exercise</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              <p className="text-xs text-slate-300 leading-relaxed mb-4 pl-11.5">
                {m.description}
              </p>

              {/* Skills tags */}
              <div className="flex flex-wrap gap-2 pl-11.5">
                {m.skills_covered?.map((skill, sIdx) => (
                  <span 
                    key={sIdx}
                    className="text-[11px] font-mono px-2.5 py-1 rounded-md bg-white/5 border border-white/5 text-slate-300"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
