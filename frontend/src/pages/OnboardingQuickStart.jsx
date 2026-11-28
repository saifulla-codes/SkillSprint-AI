import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';
import { Cpu, Database, Globe, Code2, ArrowRight, Zap, CheckCircle2, Split } from 'lucide-react';

export default function OnboardingQuickStart({ onComplete }) {
  const { markOnboardingDone, updateUserProfile, refreshUser } = useAuth();
  const [selectedGoal, setSelectedGoal] = useState('AI/ML');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    // Log idempotent exposure event to Variant A
    api.logExposure({ step: 'onboarding_view', metadata: { variant: 'quick_start' } }).catch(console.error);
  }, []);

  const goals = [
    {
      id: "AI/ML",
      title: "AI & Machine Learning",
      icon: Cpu,
      badge: "Fastest Growing",
      desc: "Master numerical tensors, neural backpropagation, and transformer attention."
    },
    {
      id: "Data Science",
      title: "Data Science & Statistics",
      icon: Database,
      badge: "High Demand",
      desc: "Robust empirical inference, outlier detection, and predictive modeling."
    },
    {
      id: "Web Development",
      title: "Full-Stack Web Systems",
      icon: Globe,
      badge: "Practical",
      desc: "Modern React state pipelines, async event loop, and REST APIs."
    },
    {
      id: "Python Development",
      title: "Python Systems Developer",
      icon: Code2,
      badge: "Core Engineering",
      desc: "Advanced dunder protocols, concurrency, and scalable architectures."
    }
  ];

  const handleStart = async () => {
    setIsSubmitting(true);
    try {
      const res = await api.quickStart({ career_goal: selectedGoal });
      if (updateUserProfile) {
        updateUserProfile({ career_goal: selectedGoal });
      }
      if (refreshUser) {
        refreshUser().catch(console.error);
      }
      markOnboardingDone();
      onComplete(res);
    } catch (err) {
      console.error("Quick start onboarding error:", err);
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0F17] flex items-center justify-center p-6 text-slate-100">
      <div className="w-full max-w-2xl">
        {/* Flagsmith Variant Identifier Banner */}
        <div className="flex items-center justify-between p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-xs text-amber-300 mb-6">
          <div className="flex items-center space-x-2">
            <Split className="w-4 h-4 text-amber-400" />
            <span className="font-semibold">Flagsmith Experiment: Variant A (Quick Start)</span>
          </div>
          <span className="text-[11px] font-mono text-amber-400/80">Low Friction Mode</span>
        </div>

        <div className="p-8 rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl">
          <div className="inline-flex items-center space-x-2 px-2.5 py-1 rounded-md bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-xs font-medium mb-3">
            <Zap className="w-3.5 h-3.5" />
            <span>Instant Sprint Setup</span>
          </div>

          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight mb-2">
            Select your technical trajectory
          </h1>
          <p className="text-xs sm:text-sm text-slate-400 mb-6">
            Pick your focus area. We will instantly initialize your curriculum and drop you directly into today's first coding challenge.
          </p>

          {/* Goal Selector Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-8">
            {goals.map((g) => {
              const Icon = g.icon;
              const isSelected = selectedGoal === g.id;
              return (
                <div
                  key={g.id}
                  onClick={() => setSelectedGoal(g.id)}
                  className={`p-4 rounded-xl border cursor-pointer transition-all duration-150 flex flex-col justify-between ${
                    isSelected
                      ? 'bg-indigo-600/15 border-indigo-500 text-white shadow-lg shadow-indigo-500/10'
                      : 'bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700 hover:bg-slate-950'
                  }`}
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className={`p-2 rounded-lg ${isSelected ? 'bg-indigo-600 text-white' : 'bg-slate-900 text-slate-400'}`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    {isSelected ? (
                      <CheckCircle2 className="w-4 h-4 text-indigo-400" />
                    ) : (
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                        {g.badge}
                      </span>
                    )}
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold mb-1">{g.title}</h3>
                    <p className="text-[11px] text-slate-400 leading-snug">{g.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Action Button */}
          <button
            onClick={handleStart}
            disabled={isSubmitting}
            className="w-full py-3.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-semibold text-xs sm:text-sm shadow-xl shadow-indigo-600/25 flex items-center justify-center space-x-2 transition-all disabled:opacity-50"
          >
            <span>{isSubmitting ? 'Generating Roadmap...' : 'Initialize Roadmap & Start Task 1'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
