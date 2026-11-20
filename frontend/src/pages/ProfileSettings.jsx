import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { Settings, Split, Save, CheckCircle2 } from 'lucide-react';

export default function ProfileSettings() {
  const { user, variant, refreshUser } = useAuth();
  const [displayName, setDisplayName] = useState(user?.profile?.display_name || '');
  const [dailyMinutes, setDailyMinutes] = useState(user?.profile?.daily_goal_minutes || 20);
  const [experienceLevel, setExperienceLevel] = useState(user?.profile?.experience_level || 'Beginner');
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (user?.profile) {
      setDisplayName(prev => prev || user.profile.display_name || '');
      setDailyMinutes(prev => prev || user.profile.daily_goal_minutes || 20);
      setExperienceLevel(prev => prev || user.profile.experience_level || 'Beginner');
    }
  }, [user]);

  const handleSave = async (e) => {
    e.preventDefault();
    setIsSaving(true);
    setSaveSuccess(false);
    try {
      await api.updateProfile({
        display_name: displayName,
        daily_goal_minutes: dailyMinutes,
        experience_level: experienceLevel
      });
      await refreshUser();
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      console.error("Profile update failed:", err);
    } finally {
      setIsSaving(false);
    }
  };

  const profile = user?.profile || {};

  return (
    <div className="flex-1 p-6 sm:p-8 overflow-y-auto space-y-6 max-w-4xl mx-auto w-full">
      {/* Header */}
      <div className="pb-4 border-b border-white/5">
        <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
          <Settings className="w-6 h-6 text-slate-400" />
          <span>Engineer Profile & Preferences</span>
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Manage your sprint targets, display handle, and inspect Flagsmith experiment metadata.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left Column: Stats & Flagsmith Identity */}
        <div className="space-y-4">
          <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 text-center space-y-3">
            <div className="w-16 h-16 rounded-full bg-gradient-to-tr from-indigo-500 to-purple-600 flex items-center justify-center text-xl font-bold text-white mx-auto shadow-xl">
              {profile.display_name ? profile.display_name[0].toUpperCase() : 'U'}
            </div>
            <div>
              <h2 className="text-base font-bold text-white">{profile.display_name}</h2>
              <p className="text-xs text-slate-400 font-mono">{user?.email}</p>
            </div>
            <div className="pt-3 border-t border-slate-800 flex justify-center space-x-4 text-xs font-mono">
              <div>
                <span className="text-amber-400 font-bold block">{profile.streak_count || 0}</span>
                <span className="text-[10px] text-slate-500 uppercase">Streak</span>
              </div>
              <div>
                <span className="text-indigo-400 font-bold block">{profile.total_points || 0}</span>
                <span className="text-[10px] text-slate-500 uppercase">Points</span>
              </div>
            </div>
          </div>

          {/* Flagsmith Experiment Diagnostic Box */}
          <div className="p-5 rounded-2xl bg-slate-900 border border-slate-800 text-xs space-y-2.5">
            <div className="flex items-center space-x-2 text-indigo-400 font-semibold">
              <Split className="w-4 h-4" />
              <span>Flagsmith Assignment Record</span>
            </div>
            <div className="space-y-1.5 text-[11px] font-mono">
              <div className="flex justify-between">
                <span className="text-slate-500">Identity:</span>
                <span className="text-slate-300">user_{user?.id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Experiment:</span>
                <span className="text-slate-300 truncate max-w-[150px]">onboarding_flow_exp</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Assigned Variant:</span>
                <span className="text-emerald-400 font-bold">{variant}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Persistence:</span>
                <span className="text-slate-300">Deterministic Hash</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Edit Form */}
        <div className="md:col-span-2">
          <form onSubmit={handleSave} className="p-6 rounded-2xl bg-slate-900 border border-slate-800 space-y-5">
            <h3 className="text-sm font-bold text-white tracking-tight pb-3 border-b border-slate-800">
              Update Preferences
            </h3>

            {saveSuccess && (
              <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-xs flex items-center space-x-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>Preferences saved successfully!</span>
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Display Name</label>
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-indigo-500"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Daily Commitment (Minutes)</label>
              <select
                value={dailyMinutes}
                onChange={(e) => setDailyMinutes(parseInt(e.target.value))}
                className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-indigo-500"
              >
                <option value={15}>15 Minutes / Day</option>
                <option value={20}>20 Minutes / Day</option>
                <option value={30}>30 Minutes / Day</option>
                <option value={45}>45 Minutes / Day</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Self-Reported Experience Level</label>
              <div className="grid grid-cols-3 gap-2">
                {['Beginner', 'Intermediate', 'Advanced'].map(lvl => (
                  <button
                    key={lvl}
                    type="button"
                    onClick={() => setExperienceLevel(lvl)}
                    className={`py-2 px-3 rounded-lg text-xs font-semibold border ${
                      experienceLevel === lvl
                        ? 'bg-indigo-600 text-white border-indigo-500'
                        : 'bg-slate-950 text-slate-400 border-slate-800'
                    }`}
                  >
                    {lvl}
                  </button>
                ))}
              </div>
            </div>

            <div className="pt-2">
              <button
                type="submit"
                disabled={isSaving}
                className="px-6 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold shadow-lg shadow-indigo-600/20 flex items-center space-x-2 transition-all disabled:opacity-50"
              >
                <Save className="w-3.5 h-3.5" />
                <span>{isSaving ? 'Saving...' : 'Save Changes'}</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
