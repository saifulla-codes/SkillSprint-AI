import React from 'react';
import { 
  LayoutDashboard, 
  Map, 
  Code2, 
  BarChart3, 
  Bot, 
  Settings, 
  FlaskConical,
  ExternalLink 
} from 'lucide-react';

export default function Sidebar({ currentView, setCurrentView }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'roadmap', label: 'Learning Roadmap', icon: Map },
    { id: 'tasks', label: 'Daily Coding Arena', icon: Code2 },
    { 
      id: 'experiment', 
      label: 'Experiment Hub', 
      icon: FlaskConical,
      badge: 'Track 01',
      badgeColor: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30'
    },
    { id: 'ai-assistant', label: 'AI Tutor (Gemini)', icon: Bot },
    { id: 'settings', label: 'Track & Profile', icon: Settings },
  ];

  return (
    <aside className="w-64 border-r border-white/10 bg-[#0B0F17] flex flex-col justify-between shrink-0 h-[calc(100vh-4rem)]">
      {/* Navigation Links */}
      <div className="p-4 space-y-1.5">
        <div className="px-3 pb-2 text-[10px] font-mono tracking-wider uppercase text-slate-500 font-semibold">
          Platform Workspace
        </div>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentView === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setCurrentView(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all duration-150 ${
                isActive
                  ? 'bg-indigo-600/15 text-indigo-300 border border-indigo-500/30 shadow-sm shadow-indigo-500/5'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-white/5 border border-transparent'
              }`}
            >
              <div className="flex items-center space-x-3">
                <Icon className={`w-4 h-4 ${isActive ? 'text-indigo-400' : 'text-slate-500'}`} />
                <span>{item.label}</span>
              </div>
              {item.badge && (
                <span className={`text-[10px] font-mono uppercase px-1.5 py-0.5 rounded border ${item.badgeColor}`}>
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Flagsmith Local Service Health Footer */}
      <div className="p-4 border-t border-white/5 bg-slate-950/40">
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-[11px]">
          <div className="flex items-center justify-between mb-1">
            <span className="font-semibold text-slate-200 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              Flagsmith Engine
            </span>
            <span className="font-mono text-[9px] text-slate-500">v2.293</span>
          </div>
          <p className="text-slate-400 text-[10px] leading-tight mb-2">
            Connected at <span className="font-mono text-slate-300">localhost:8000</span>
          </p>
          <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1.5 border-t border-slate-800/80">
            <span>Project: <strong className="text-slate-300">SkillSprint AI</strong></span>
            <a 
              href="http://localhost:8000" 
              target="_blank" 
              rel="noreferrer"
              className="text-indigo-400 hover:text-indigo-300 flex items-center gap-0.5"
            >
              Console <ExternalLink className="w-2.5 h-2.5" />
            </a>
          </div>
        </div>
      </div>
    </aside>
  );
}
