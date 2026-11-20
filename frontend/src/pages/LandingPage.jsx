import React from 'react';
import { 
  Sparkles, 
  ArrowRight, 
  Code2, 
  Cpu, 
  Database, 
  Globe, 
  Split, 
  BarChart3, 
  CheckCircle, 
  Flame, 
  Bot, 
  ShieldCheck 
} from 'lucide-react';

export default function LandingPage({ onGetStarted, onExploreExperiment }) {
  const tracks = [
    {
      title: "AI & Machine Learning",
      icon: Cpu,
      color: "from-indigo-500 to-violet-600",
      skills: ["NumPy Vectorization", "Gradient Descent", "Transformers", "LLM Inference"],
      desc: "From tensor math to deploying real-time LLM architectures."
    },
    {
      title: "Data Science",
      icon: Database,
      color: "from-blue-500 to-cyan-600",
      skills: ["Pandas Analytics", "Hypothesis Testing", "Feature Engineering", "XGBoost"],
      desc: "Robust empirical modeling, statistical inference, and insight mining."
    },
    {
      title: "Full-Stack Web Dev",
      icon: Globe,
      color: "from-emerald-500 to-teal-600",
      skills: ["React 19 Hooks", "Async Event Loop", "REST APIs", "PostgreSQL"],
      desc: "High-performance reactive frontends and production backend APIs."
    },
    {
      title: "Python Systems Dev",
      icon: Code2,
      color: "from-amber-500 to-orange-600",
      skills: ["Metaclasses", "AsyncIO Loops", "LRU Caches", "Pytest Architecture"],
      desc: "Deep Python internals, concurrency, and enterprise design patterns."
    }
  ];

  return (
    <div className="min-h-screen bg-[#0B0F17] text-slate-100 flex flex-col selection:bg-indigo-500 selection:text-white">
      {/* Top Navbar */}
      <header className="h-20 border-b border-white/10 px-8 flex items-center justify-between max-w-7xl mx-auto w-full">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-500/25">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="text-xl font-bold tracking-tight text-white">
            SkillSprint <span className="text-indigo-400">AI</span>
          </span>
        </div>

        <div className="flex items-center space-x-4">
          <button
            onClick={onExploreExperiment}
            className="hidden sm:flex items-center space-x-1.5 px-3.5 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-xs font-medium text-slate-300 border border-white/10 transition-colors"
          >
            <Split className="w-3.5 h-3.5 text-indigo-400" />
            <span>Experiment Center</span>
          </button>
          <button
            onClick={() => onGetStarted(false)}
            className="text-xs font-semibold text-slate-300 hover:text-white transition-colors"
          >
            Sign In
          </button>
          <button
            onClick={() => onGetStarted(true)}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/30 transition-all hover:scale-105 active:scale-95"
          >
            Start Your Sprint
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col items-center justify-center px-6 pt-16 pb-24 text-center max-w-5xl mx-auto">
        {/* Hackathon Track 01 Banner */}
        <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-indigo-950/60 border border-indigo-500/30 text-indigo-300 text-xs font-medium mb-8 animate-in fade-in slide-in-from-bottom-2 shadow-sm shadow-indigo-500/10">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          <span>Toggle Wars 2026 — Track 01: Test Something Real</span>
          <span className="text-indigo-400 font-mono text-[11px] px-1.5 py-0.2 rounded bg-indigo-500/20">Flagsmith Live A/B</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white max-w-4xl leading-[1.15] mb-6">
          Turn Career Ambitions Into <br />
          <span className="bg-gradient-to-r from-indigo-400 via-violet-300 to-indigo-200 bg-clip-text text-transparent">
            Measurable Code Mastery.
          </span>
        </h1>

        <p className="text-base sm:text-lg text-slate-400 max-w-2xl leading-relaxed mb-10">
          Personalised engineering roadmaps, structured daily coding sprints, and contextual Gemini AI tutoring. 
          Tested in real-time with Flagsmith multivariate experiment assignments.
        </p>

        <div className="flex flex-col sm:flex-row items-center gap-4 mb-16">
          <button
            onClick={() => onGetStarted(true)}
            className="w-full sm:w-auto px-8 py-3.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-semibold text-sm shadow-xl shadow-indigo-500/25 flex items-center justify-center space-x-2.5 transition-all hover:scale-[1.02] active:scale-[0.98]"
          >
            <span>Begin Learning Sprint</span>
            <ArrowRight className="w-4 h-4" />
          </button>
          <button
            onClick={onExploreExperiment}
            className="w-full sm:w-auto px-6 py-3.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white font-medium text-sm border border-slate-800 transition-all flex items-center justify-center space-x-2"
          >
            <BarChart3 className="w-4 h-4 text-indigo-400" />
            <span>View Experiment Analytics</span>
          </button>
        </div>

        {/* Experiment Hypothesis Card (Crucial for Hackathon Judges) */}
        <div className="w-full text-left p-6 sm:p-8 rounded-2xl bg-gradient-to-b from-slate-900/90 to-slate-950/90 border border-slate-800 shadow-2xl mb-20 relative overflow-hidden">
          <div className="absolute top-0 right-0 w-96 h-96 bg-indigo-500/5 rounded-full blur-3xl pointer-events-none"></div>
          
          <div className="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
            <div className="flex items-center space-x-2">
              <Split className="w-4 h-4 text-indigo-400" />
              <span className="text-sm font-semibold text-white">Live Product Experiment: Onboarding Dynamics</span>
            </div>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              Flagsmith Multivariate Split (50/50)
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-xs text-slate-300">
            <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center space-x-2 text-amber-300 font-semibold mb-2">
                <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                <span>Variant A — Quick Start (Friction Reduction)</span>
              </div>
              <p className="text-slate-400 leading-relaxed">
                1-click career goal selection immediately routing the student to their first coding exercise. 
                <strong className="text-slate-200"> Hypothesis:</strong> Yields higher initial onboarding completion, but potential drop-off on first task.
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center space-x-2 text-emerald-300 font-semibold mb-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                <span>Variant B — Guided Start (Diagnostic Calibration)</span>
              </div>
              <p className="text-slate-400 leading-relaxed">
                3-question diagnostic (experience, weekly hours, learning style) generating a custom roadmap before Task 1. 
                <strong className="text-slate-200"> Hypothesis:</strong> Creates emotional buy-in leading to significantly higher <code className="text-indigo-300">first_task_completed</code> rates.
              </p>
            </div>
          </div>
        </div>

        {/* 4 Career Tracks Grid */}
        <div className="w-full">
          <div className="text-left mb-8">
            <h2 className="text-2xl font-bold text-white tracking-tight">Structured Career Tracks</h2>
            <p className="text-sm text-slate-400">Battle-tested learning paths with daily hands-on coding challenges.</p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-left">
            {tracks.map((track, i) => {
              const Icon = track.icon;
              return (
                <div 
                  key={i}
                  className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-slate-700 transition-all duration-200 group flex flex-col justify-between"
                >
                  <div>
                    <div className={`w-10 h-10 rounded-lg bg-gradient-to-tr ${track.color} flex items-center justify-center text-white mb-4 shadow-md`}>
                      <Icon className="w-5 h-5" />
                    </div>
                    <h3 className="text-base font-semibold text-white mb-1.5 group-hover:text-indigo-300 transition-colors">{track.title}</h3>
                    <p className="text-xs text-slate-400 leading-relaxed mb-4">{track.desc}</p>
                  </div>
                  <div>
                    <div className="text-[10px] font-mono uppercase text-slate-500 font-medium mb-1.5">Core Modules</div>
                    <div className="flex flex-wrap gap-1.5">
                      {track.skills.map((s, idx) => (
                        <span key={idx} className="text-[10px] px-2 py-0.5 rounded bg-white/5 border border-white/5 text-slate-300 font-mono">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/10 py-8 px-8 text-center text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <p>© 2026 SkillSprint AI — Toggle Wars Hackathon Project (Track 01: Test Something Real).</p>
          <div className="flex items-center space-x-6 text-slate-400">
            <span>Powered by Flagsmith</span>
            <span>•</span>
            <span>Gemini 2.5 Flash</span>
            <span>•</span>
            <span>PostgreSQL</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
