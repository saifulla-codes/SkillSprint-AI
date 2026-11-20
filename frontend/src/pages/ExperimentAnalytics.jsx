import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { 
  Split, 
  AlertTriangle, 
  RefreshCw, 
  Server, 
  Cpu 
} from 'lucide-react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  Tooltip, 
  ResponsiveContainer, 
  CartesianGrid 
} from 'recharts';

export default function ExperimentAnalytics() {
  const [cohort, setCohort] = useState('live'); // 'live' or 'simulated'
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchAnalytics = async (selectedCohort, isManualRefresh = false) => {
    if (isManualRefresh) setIsRefreshing(true);
    try {
      const res = await api.getAnalytics(selectedCohort);
      setData(res);
    } catch (err) {
      console.error("Failed to load experiment analytics:", err);
    } finally {
      if (isManualRefresh) setIsRefreshing(false);
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics(cohort, false);
  }, [cohort]);

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        <div className="flex items-center space-x-2 text-xs">
          <div className="w-4 h-4 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
          <span>Loading experiment telemetry from Flagsmith & PostgreSQL...</span>
        </div>
      </div>
    );
  }

  const exp = data?.experiment || {};
  const flagsmith = data?.flagsmith || {};
  const varA = exp?.variant_a || {};
  const varB = exp?.variant_b || {};
  const comp = exp?.comparison || {};
  const sampleStatus = exp?.sample_size_status || {};

  // Funnel comparison data for Recharts
  const funnelChartData = [
    {
      stage: 'Exposed',
      'Variant A (Quick)': varA.sample_size || 0,
      'Variant B (Guided)': varB.sample_size || 0,
    },
    {
      stage: 'Onboarded',
      'Variant A (Quick)': varA.onboarding_completed || 0,
      'Variant B (Guided)': varB.onboarding_completed || 0,
    },
    {
      stage: 'Task 1 Started',
      'Variant A (Quick)': varA.first_task_started || 0,
      'Variant B (Guided)': varB.first_task_started || 0,
    },
    {
      stage: 'Task 1 Completed (Primary)',
      'Variant A (Quick)': varA.first_task_completed || 0,
      'Variant B (Guided)': varB.first_task_completed || 0,
    }
  ];

  const isLive = cohort === 'live';

  return (
    <div className="flex-1 p-6 sm:p-8 overflow-y-auto space-y-6 max-w-7xl mx-auto w-full">
      {/* Header & Cohort Switcher */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-white/5">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
              <Split className="w-6 h-6 text-indigo-400" />
              <span>Experiment Analytics Hub</span>
            </h1>
            <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              Track 01: Test Something Real
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Real-time conversion telemetry and two-proportion hypothesis tests evaluated against Flagsmith multivariate splits.
          </p>
        </div>

        {/* Dataset Switcher Toggle */}
        <div className="flex items-center space-x-3">
          <div className="p-1 rounded-xl bg-slate-900 border border-slate-800 flex items-center text-xs">
            <button
              onClick={() => setCohort('live')}
              className={`px-3 py-1.5 rounded-lg font-medium transition-all ${
                isLive 
                  ? 'bg-indigo-600 text-white shadow-sm' 
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              ● Live DB Data ({varA.sample_size + varB.sample_size} Users)
            </button>
            <button
              onClick={() => setCohort('simulated')}
              className={`px-3 py-1.5 rounded-lg font-medium transition-all ${
                !isLive 
                  ? 'bg-indigo-600 text-white shadow-sm' 
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              ★ 500-User Cohort Model
            </button>
          </div>

          <button
            onClick={() => fetchAnalytics(cohort, true)}
            disabled={isRefreshing}
            className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-400 hover:text-white transition-colors"
            title="Refresh Telemetry"
          >
            <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin text-indigo-400' : ''}`} />
          </button>
        </div>
      </div>

      {/* Dataset Notice & Scientific Honesty Banner */}
      <div className={`p-4 rounded-xl border flex items-start space-x-3 text-xs ${
        isLive 
          ? 'bg-amber-950/20 border-amber-500/30 text-amber-300' 
          : 'bg-indigo-950/20 border-indigo-500/30 text-indigo-300'
      }`}>
        <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-semibold">
            {isLive ? 'Real Production Data Mode Active' : 'Monte Carlo 500-User Scale Simulation Active'}
          </p>
          <p className="text-[11px] text-slate-300 leading-relaxed">
            {isLive 
              ? (sampleStatus.is_sufficient 
                  ? 'Sample size is sufficient to declare statistical power at alpha = 0.05.'
                  : `${sampleStatus.status_message} (N_A = ${varA.sample_size}, N_B = ${varB.sample_size}). SkillSprint AI never fabricates fake significance. Toggle to the 500-User Cohort model to see large-scale statistical asymptotic behavior.`)
              : 'Demonstrating statistical convergence and conversion funnel behavior at N=500 per variant. Generated with verified empirical drop-off distributions without altering authentic production database logs.'}
          </p>
        </div>
      </div>

      {/* Flagsmith Local Engine Status Card */}
      <div className="p-4 rounded-2xl bg-slate-900/70 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-center text-emerald-400">
            <Server className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-xs font-bold text-white">Flagsmith Self-Hosted Server</span>
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
              <span className="text-[10px] font-mono text-emerald-400">{flagsmith.status || 'healthy'}</span>
            </div>
            <p className="text-[11px] text-slate-400">
              API Endpoint: <code className="text-indigo-300 font-mono">{flagsmith.api_url}</code> | Project: <strong className="text-slate-200">SkillSprint AI</strong> (Separate from FlagOps)
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-4 text-xs font-mono">
          <div>
            <span className="text-slate-500 text-[10px] block">FLAG KEY</span>
            <span className="text-slate-300">{exp.experiment_name}</span>
          </div>
          <div>
            <span className="text-slate-500 text-[10px] block">ALLOCATION</span>
            <span className="text-emerald-400 font-bold">50% / 50% Multivariate</span>
          </div>
        </div>
      </div>

      {/* Primary, Secondary & Velocity Metric Comparison Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Card 1: Primary Metric (first_task_completed) */}
        <div className="p-6 rounded-2xl bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div>
              <span className="text-[10px] font-mono uppercase text-indigo-400 font-semibold block">PRIMARY METRIC</span>
              <h3 className="text-base font-bold text-white tracking-tight">First Task Completion Rate</h3>
            </div>
            <div className="text-right">
              <span className="text-[10px] font-mono text-slate-400">Uplift (B vs A)</span>
              <div className={`text-base font-bold font-mono ${comp.relative_uplift_percent >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                {comp.relative_uplift_percent > 0 ? '+' : ''}{comp.relative_uplift_percent}%
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] font-mono text-slate-400 block mb-1">Variant A (Quick Start)</span>
              <div className="text-xl font-bold font-mono text-white">
                {(varA.conversion_rate * 100).toFixed(1)}%
              </div>
              <span className="text-[10px] text-slate-500">{varA.first_task_completed} / {varA.sample_size} exposed</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950 border border-indigo-500/30">
              <span className="text-[10px] font-mono text-indigo-300 block mb-1">Variant B (Guided Start)</span>
              <div className="text-xl font-bold font-mono text-emerald-400">
                {(varB.conversion_rate * 100).toFixed(1)}%
              </div>
              <span className="text-[10px] text-slate-500">{varB.first_task_completed} / {varB.sample_size} exposed</span>
            </div>
          </div>

          <p className="text-[11px] text-slate-400 leading-relaxed">
            Tests whether upfront investment in diagnostic questions creates engagement that drives higher completion of the first code sprint.
          </p>
        </div>

        {/* Card 2: Secondary Metric (onboarding_completed) */}
        <div className="p-6 rounded-2xl bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div>
              <span className="text-[10px] font-mono uppercase text-indigo-400 font-semibold block">SECONDARY METRIC</span>
              <h3 className="text-base font-bold text-white tracking-tight">Onboarding Funnel Completion</h3>
            </div>
            <div className="text-right">
              <span className="text-[10px] font-mono text-slate-400">Difference</span>
              <div className="text-base font-bold font-mono text-slate-200">
                {(comp.onboarding_difference * 100).toFixed(1)}%
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] font-mono text-slate-400 block mb-1">Variant A (Quick Start)</span>
              <div className="text-xl font-bold font-mono text-white">
                {(varA.onboarding_rate * 100).toFixed(1)}%
              </div>
              <span className="text-[10px] text-slate-500">{varA.onboarding_completed} / {varA.sample_size} exposed</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] font-mono text-slate-400 block mb-1">Variant B (Guided Start)</span>
              <div className="text-xl font-bold font-mono text-white">
                {(varB.onboarding_rate * 100).toFixed(1)}%
              </div>
              <span className="text-[10px] text-slate-500">{varB.onboarding_completed} / {varB.sample_size} exposed</span>
            </div>
          </div>

          <p className="text-[11px] text-slate-400 leading-relaxed">
            Observes the drop-off rate created by introducing assessment questions vs a 1-click start.
          </p>
        </div>

        {/* Card 3: Velocity Metric (time_to_first_task) */}
        <div className="p-6 rounded-2xl bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div>
              <span className="text-[10px] font-mono uppercase text-indigo-400 font-semibold block">VELOCITY METRIC</span>
              <h3 className="text-base font-bold text-white tracking-tight">Time to First Task</h3>
            </div>
            <div className="text-right">
              <span className="text-[10px] font-mono text-slate-400">Difference</span>
              <div className="text-base font-bold font-mono text-emerald-400">
                {comp.time_to_first_task_diff_seconds !== null && comp.time_to_first_task_diff_seconds !== undefined
                  ? `${comp.time_to_first_task_diff_seconds > 0 ? '-' : '+'}${Math.abs(comp.time_to_first_task_diff_seconds)}s`
                  : 'N/A'}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800">
              <span className="text-[10px] font-mono text-slate-400 block mb-1">Variant A (Quick Start)</span>
              <div className="text-xl font-bold font-mono text-white">
                {varA.time_to_first_task?.formatted_avg || 'N/A'}
              </div>
              <span className="text-[10px] text-slate-500">
                {varA.time_to_first_task?.sample_size > 0 
                  ? `Median: ${varA.time_to_first_task.median_seconds}s (N=${varA.time_to_first_task.sample_size})` 
                  : 'No completions yet'}
              </span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950 border border-indigo-500/30">
              <span className="text-[10px] font-mono text-indigo-300 block mb-1">Variant B (Guided Start)</span>
              <div className="text-xl font-bold font-mono text-emerald-400">
                {varB.time_to_first_task?.formatted_avg || 'N/A'}
              </div>
              <span className="text-[10px] text-slate-500">
                {varB.time_to_first_task?.sample_size > 0 
                  ? `Median: ${varB.time_to_first_task.median_seconds}s (N=${varB.time_to_first_task.sample_size})` 
                  : 'No completions yet'}
              </span>
            </div>
          </div>

          <p className="text-[11px] text-slate-400 leading-relaxed">
            Measures cognitive readiness: Evaluates whether guided calibration speeds up time-to-completion once students begin Task 1.
          </p>
        </div>
      </div>

      {/* Visual Funnel Comparison Chart (Recharts) */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-white tracking-tight">Conversion Funnel Progression</h3>
            <p className="text-xs text-slate-400">Comparing drop-off from exposure through first challenge completion.</p>
          </div>
          <div className="flex items-center space-x-4 text-xs font-mono">
            <div className="flex items-center space-x-1.5">
              <span className="w-3 h-3 rounded bg-amber-500"></span>
              <span className="text-slate-300">Variant A (Quick)</span>
            </div>
            <div className="flex items-center space-x-1.5">
              <span className="w-3 h-3 rounded bg-indigo-500"></span>
              <span className="text-slate-300">Variant B (Guided)</span>
            </div>
          </div>
        </div>

        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={funnelChartData} margin={{ top: 10, right: 20, left: 0, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="stage" stroke="#64748b" tick={{ fontSize: 11 }} />
              <YAxis stroke="#64748b" tick={{ fontSize: 11 }} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '11px' }}
                itemStyle={{ color: '#e2e8f0' }}
              />
              <Bar dataKey="Variant A (Quick)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Variant B (Guided)" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Statistical Hypothesis Test Engine Table */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Cpu className="w-4 h-4 text-indigo-400" />
            <h3 className="text-sm font-bold text-white tracking-tight">Statistical Hypothesis Testing Engine</h3>
          </div>
          <span className="text-[10px] font-mono text-slate-400">Two-Proportion Z-Test</span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
          <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-[10px] font-mono text-slate-500 block mb-1">Z-STATISTIC</span>
            <span className="text-lg font-bold font-mono text-white">{comp.z_statistic ?? 0.0}</span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-[10px] font-mono text-slate-500 block mb-1">TWO-TAILED P-VALUE</span>
            <span className={`text-lg font-bold font-mono ${comp.p_value < 0.05 ? 'text-emerald-400' : 'text-slate-300'}`}>
              {comp.p_value ?? 1.0}
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-[10px] font-mono text-slate-500 block mb-1">95% CONFIDENCE INTERVAL</span>
            <span className="text-xs font-bold font-mono text-slate-200">
              [{comp.confidence_interval_95?.lower ?? 0}, {comp.confidence_interval_95?.upper ?? 0}]
            </span>
          </div>

          <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-[10px] font-mono text-slate-500 block mb-1">VERDICT</span>
            <span className={`text-xs font-bold font-mono uppercase ${comp.is_significant ? 'text-emerald-400' : 'text-amber-400'}`}>
              {comp.is_significant ? 'Significant (p < 0.05)' : 'Underpowered / Inconclusive'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
