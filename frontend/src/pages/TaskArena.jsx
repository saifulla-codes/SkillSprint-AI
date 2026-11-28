import React, { useState, useEffect, useRef } from 'react';
import confetti from 'canvas-confetti';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { 
  Play, 
  CheckCircle2, 
  RotateCcw, 
  Bot, 
  Clock, 
  Send, 
  Sparkles, 
  AlertCircle, 
  Terminal,
  FileCode2,
  X
} from 'lucide-react';

export default function TaskArena() {
  const { refreshUser, updateUserProfile } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [selectedTask, setSelectedTask] = useState(null);
  const [code, setCode] = useState('');
  const [testResults, setTestResults] = useState(null);
  const [isRunningTests, setIsRunningTests] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submissionSuccess, setSubmissionSuccess] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [isLoading, setIsLoading] = useState(true);

  // AI Tutor drawer states
  const [showAiDrawer, setShowAiDrawer] = useState(false);
  const [aiQuestion, setAiQuestion] = useState('');
  const [aiResponse, setAiResponse] = useState(null);
  const [isAiLoading, setIsAiLoading] = useState(false);

  // Timer reference
  const timerRef = useRef(null);

  const selectTask = (task) => {
    setSelectedTask(task);
    setCode(task.submitted_code || task.starter_code || '# Write solution here\n');
    setTestResults(null);
    setSubmissionSuccess(null);
    setElapsedSeconds(0);

    // Call startTask on backend to record first_task_started
    api.startTask(task.id).catch(console.error);

    // Reset and start timer
    clearInterval(timerRef.current);
    timerRef.current = setInterval(() => {
      setElapsedSeconds(prev => prev + 1);
    }, 1000);
  };

  const loadTasks = async () => {
    try {
      const res = await api.getTodayTasks();
      const taskList = res.tasks || [];
      setTasks(taskList);
      if (taskList.length > 0) {
        selectTask(taskList[0]);
      }
    } catch (err) {
      console.error("Failed to load tasks:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadTasks();
    return () => clearInterval(timerRef.current);
  }, []);

  const formatTime = (secs) => {
    const mins = Math.floor(secs / 60);
    const s = secs % 60;
    return `${mins.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  const handleRunTests = async () => {
    if (!selectedTask) return;
    setIsRunningTests(true);
    try {
      const res = await api.validateTask(selectedTask.id, { code });
      setTestResults({
        allPassed: res.all_passed,
        error: res.error,
        tests: res.tests || [],
        executionTimeMs: res.execution_time_ms,
        sandboxTier: res.sandbox_tier,
        sandboxLimitation: res.sandbox_limitation
      });
    } catch (err) {
      setTestResults({
        allPassed: false,
        error: err.data?.error || err.message || 'Execution error',
        tests: err.data?.validation?.tests || []
      });
    } finally {
      setIsRunningTests(false);
    }
  };

  const handleSubmitSolution = async () => {
    if (!selectedTask) return;
    setIsSubmitting(true);
    try {
      const res = await api.completeTask(selectedTask.id, {
        submitted_code: code,
        time_taken_seconds: elapsedSeconds
      });

      setSubmissionSuccess(res);
      clearInterval(timerRef.current);

      // Trigger Confetti Celebration!
      confetti({
        particleCount: 100,
        spread: 70,
        origin: { y: 0.6 }
      });

      // Update task list status locally
      setTasks(prev => prev.map(t => t.id === selectedTask.id ? { ...t, user_status: 'completed' } : t));

      // Synchronize authoritative user profile across navigation and cockpit
      if (updateUserProfile && (res.streak_count !== undefined || res.total_points !== undefined)) {
        updateUserProfile({
          streak_count: res.streak_count,
          total_points: res.total_points
        });
      }
      if (refreshUser) {
        refreshUser().catch(console.error);
      }
    } catch (err) {
      console.error("Submission failed:", err);
      if (err.data?.validation) {
        setTestResults({
          allPassed: false,
          error: err.data?.error || "Validation failed before completion",
          tests: err.data?.validation?.tests || []
        });
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleAskAi = async (mode = 'hint') => {
    if (!selectedTask) return;
    setIsAiLoading(true);
    setAiResponse(null);
    try {
      if (mode === 'hint') {
        const res = await api.getTaskHint({
          task_id: selectedTask.id,
          submitted_code: code,
          current_error: testResults?.allPassed ? 'None' : 'Some test cases failing or code incomplete'
        });
        setAiResponse(res.hint);
      } else {
        const res = await api.explainConcept({
          task_id: selectedTask.id,
          question: aiQuestion || `Explain the core engineering concepts behind ${selectedTask.title}`,
          career_goal: selectedTask.career_goal
        });
        setAiResponse(res.explanation);
      }
    } catch (err) {
      console.error("AI Assistant error:", err);
      setAiResponse("AI Assistant is currently recalibrating. Please try again shortly.");
    } finally {
      setIsAiLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center p-8 text-slate-400">
        <div className="flex items-center space-x-2 text-xs">
          <div className="w-4 h-4 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
          <span>Loading coding arena...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col h-[calc(100vh-4rem)] bg-[#0B0F17] overflow-hidden">
      {/* Top Arena Bar */}
      <div className="h-14 border-b border-white/10 px-6 flex items-center justify-between shrink-0 bg-slate-950/60">
        <div className="flex items-center space-x-3">
          <FileCode2 className="w-4 h-4 text-indigo-400" />
          {/* Task Selector Dropdown */}
          <select
            value={selectedTask?.id || ''}
            onChange={(e) => {
              const t = tasks.find(item => item.id === parseInt(e.target.value));
              if (t) selectTask(t);
            }}
            className="bg-slate-900 border border-slate-800 rounded-lg text-xs font-semibold text-white px-3 py-1.5 focus:border-indigo-500 focus:outline-none"
          >
            {tasks.map(t => (
              <option key={t.id} value={t.id}>
                {t.is_first_task ? '★ Task 1 (Primary Metric): ' : 'Task: '} {t.title} {t.user_status === 'completed' ? '✓' : ''}
              </option>
            ))}
          </select>

          {selectedTask?.is_first_task && (
            <span className="hidden sm:inline text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              Experiment Primary Conversion Target
            </span>
          )}
        </div>

        {/* Right Info: Timer & AI Trigger */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-1.5 px-3 py-1 rounded-md bg-slate-900 border border-slate-800 text-xs font-mono text-slate-300">
            <Clock className="w-3.5 h-3.5 text-slate-400" />
            <span>{formatTime(elapsedSeconds)}</span>
          </div>

          <button
            onClick={() => setShowAiDrawer(!showAiDrawer)}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-violet-600/15 hover:bg-violet-600/25 border border-violet-500/30 text-violet-300 text-xs font-medium transition-colors"
          >
            <Bot className="w-3.5 h-3.5 text-violet-400" />
            <span>AI Tutor (Gemini)</span>
          </button>
        </div>
      </div>

      {/* Main Split Pane */}
      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden relative">
        {/* Left Pane: Instructions & Test Cases */}
        <div className="w-full lg:w-1/2 border-b lg:border-b-0 lg:border-r border-white/10 p-6 overflow-y-auto space-y-5 bg-[#0B0F17]">
          <div>
            <div className="flex items-center space-x-2 mb-2">
              <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-semibold">
                {selectedTask?.difficulty}
              </span>
              <span className="text-[10px] font-mono text-slate-400">
                ~{selectedTask?.estimated_minutes} Mins
              </span>
              <span className="text-[10px] font-mono text-amber-400">
                +{selectedTask?.points} Points
              </span>
            </div>

            <h1 className="text-xl font-bold text-white tracking-tight">
              {selectedTask?.title}
            </h1>
            <p className="text-xs text-slate-300 leading-relaxed mt-2">
              {selectedTask?.description}
            </p>
          </div>

          {/* Instructions Box */}
          <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
            <div className="text-xs font-semibold text-indigo-300 flex items-center gap-1.5">
              <Terminal className="w-3.5 h-3.5" />
              <span>Specification & Constraints</span>
            </div>
            <p className="text-xs text-slate-300 whitespace-pre-wrap leading-relaxed font-mono text-[11px]">
              {selectedTask?.instructions}
            </p>
          </div>

          {/* Test Cases Table */}
          <div className="space-y-2">
            <h3 className="text-xs font-bold text-slate-300">Test Cases Validation</h3>
            <div className="space-y-2">
              {selectedTask?.test_cases?.map((tc, idx) => (
                <div key={idx} className="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-xs font-mono">
                  <div className="text-slate-400 text-[11px] mb-1">Test {idx + 1}: {tc.description}</div>
                  <div className="grid grid-cols-2 gap-2 text-[10px]">
                    <div>
                      <span className="text-slate-500">Input: </span>
                      <span className="text-slate-300">{tc.input}</span>
                    </div>
                    <div>
                      <span className="text-slate-500">Expected: </span>
                      <span className="text-emerald-400">{tc.expected}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Test Runner Feedback Box */}
          {testResults && (
            <div className={`p-4 rounded-xl border ${
              testResults.allPassed 
                ? 'bg-emerald-950/30 border-emerald-500/40 text-emerald-300' 
                : 'bg-rose-950/30 border-rose-500/40 text-rose-300'
            }`}>
              <div className="flex items-center justify-between font-bold text-xs mb-2">
                <div className="flex items-center space-x-2">
                  {testResults.allPassed ? (
                    <>
                      <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                      <span>All Automated Test Cases Passed!</span>
                    </>
                  ) : (
                    <>
                      <AlertCircle className="w-4 h-4 text-rose-400" />
                      <span>Automated Test Evaluation Failed</span>
                    </>
                  )}
                </div>
                {testResults.executionTimeMs !== undefined && (
                  <span className="font-mono text-[10px] text-slate-400">
                    {testResults.executionTimeMs} ms
                  </span>
                )}
              </div>

              {testResults.error && (
                <div className="text-[11px] font-mono text-rose-300 mb-2 p-2 rounded bg-rose-950/40 border border-rose-500/30">
                  {testResults.error}
                </div>
              )}

              {testResults.tests && testResults.tests.length > 0 && (
                <div className="space-y-1.5 mt-2">
                  {testResults.tests.map((t, idx) => (
                    <div
                      key={idx}
                      className={`p-2 rounded text-[11px] font-mono border ${
                        t.passed
                          ? 'bg-emerald-950/30 border-emerald-500/20 text-emerald-300'
                          : 'bg-rose-950/30 border-rose-500/20 text-rose-300'
                      }`}
                    >
                      <div className="flex items-center justify-between font-semibold">
                        <span>{t.passed ? '✓ Passed' : '✗ Failed'}: {t.description}</span>
                      </div>
                      <div className="text-[10px] text-slate-400 mt-1 flex flex-wrap gap-x-3">
                        <span>Input: <span className="text-slate-200">{t.input}</span></span>
                        <span>Expected: <span className="text-emerald-300">{t.expected}</span></span>
                        <span>Actual: <span className={t.passed ? "text-emerald-300" : "text-rose-300"}>{t.actual}</span></span>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {testResults.sandboxLimitation && (
                <div className="text-[9px] text-slate-500 mt-2 font-mono">
                  Sandbox Tier: {testResults.sandboxTier}
                </div>
              )}
            </div>
          )}

          {/* Successful Completion Banner */}
          {submissionSuccess && (
            <div className="p-4 rounded-xl bg-gradient-to-r from-emerald-950/60 to-slate-900 border border-emerald-500/50 shadow-lg text-xs space-y-2">
              <div className="flex items-center space-x-2 text-emerald-400 font-bold">
                <Sparkles className="w-4 h-4" />
                <span>Challenge Successfully Solved & Recorded!</span>
              </div>
              <p className="text-slate-300 text-[11px]">
                Awarded <strong>+{submissionSuccess.points_awarded} pts</strong>. Current streak is now <strong>{submissionSuccess.streak_count} day(s)</strong>.
              </p>
              {submissionSuccess.is_primary_metric_achieved && (
                <div className="p-2 rounded bg-emerald-500/20 border border-emerald-500/40 text-emerald-200 text-[10px] font-mono">
                  ✓ Experiment primary conversion event (first_task_completed) logged to Flagsmith telemetry.
                </div>
              )}
            </div>
          )}
        </div>

        {/* Right Pane: Code Editor & Actions */}
        <div className="w-full lg:w-1/2 flex flex-col h-full bg-[#0E131F]">
          {/* Editor Header */}
          <div className="h-10 px-4 border-b border-white/5 flex items-center justify-between text-xs text-slate-400 bg-slate-950">
            <span className="font-mono text-[11px]">solution.py</span>
            <button
              onClick={() => setCode(selectedTask?.starter_code || '')}
              className="hover:text-white flex items-center space-x-1 text-[11px] transition-colors"
            >
              <RotateCcw className="w-3 h-3" />
              <span>Reset Code</span>
            </button>
          </div>

          {/* Code Textarea */}
          <div className="flex-1 p-4 font-mono text-xs overflow-auto">
            <textarea
              value={code}
              onChange={(e) => setCode(e.target.value)}
              spellCheck="false"
              className="w-full h-full bg-transparent resize-none text-slate-100 font-mono focus:outline-none leading-relaxed selection:bg-indigo-600/40"
              placeholder="# Write your Python solution here..."
            />
          </div>

          {/* Action Footer */}
          <div className="h-16 border-t border-white/10 px-6 flex items-center justify-between bg-slate-950">
            <button
              onClick={handleRunTests}
              disabled={isRunningTests}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center space-x-2 border border-slate-700 transition-colors disabled:opacity-50"
            >
              {isRunningTests ? (
                <>
                  <div className="w-3.5 h-3.5 border-2 border-indigo-400 border-t-transparent rounded-full animate-spin"></div>
                  <span>Evaluating...</span>
                </>
              ) : (
                <>
                  <Play className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Run Test Cases</span>
                </>
              )}
            </button>

            <button
              onClick={handleSubmitSolution}
              disabled={isSubmitting}
              className="px-6 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold shadow-lg shadow-emerald-600/20 flex items-center space-x-2 transition-all hover:scale-105 active:scale-95 disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" />
              <span>{isSubmitting ? 'Evaluating...' : 'Submit & Claim Points'}</span>
            </button>
          </div>
        </div>

        {/* Gemini AI Tutor Drawer */}
        {showAiDrawer && (
          <div className="absolute right-0 top-0 bottom-0 w-full sm:w-96 bg-slate-900 border-l border-slate-800 shadow-2xl p-5 flex flex-col justify-between z-20 animate-in slide-in-from-right duration-200">
            <div>
              <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-800">
                <div className="flex items-center space-x-2">
                  <Bot className="w-4 h-4 text-violet-400" />
                  <span className="text-xs font-bold text-white">Gemini 2.5 AI Tutor</span>
                </div>
                <button 
                  onClick={() => setShowAiDrawer(false)}
                  className="text-slate-400 hover:text-white p-1 rounded"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-3">
                <button
                  onClick={() => handleAskAi('hint')}
                  disabled={isAiLoading}
                  className="w-full py-2 px-3 rounded-lg bg-violet-600/20 hover:bg-violet-600/30 border border-violet-500/40 text-violet-300 text-xs font-semibold flex items-center justify-center space-x-2 transition-colors"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Get Progressive Pedagogical Hint</span>
                </button>

                <div className="pt-2">
                  <label className="block text-[11px] font-medium text-slate-400 mb-1">
                    Or ask a conceptual question:
                  </label>
                  <div className="flex space-x-2">
                    <input
                      type="text"
                      value={aiQuestion}
                      onChange={(e) => setAiQuestion(e.target.value)}
                      placeholder="e.g. Why divide by norms in cosine similarity?"
                      className="flex-1 px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-violet-500"
                    />
                    <button
                      onClick={() => handleAskAi('explain')}
                      disabled={isAiLoading}
                      className="px-3 py-1.5 rounded-lg bg-violet-600 hover:bg-violet-500 text-white text-xs font-bold"
                    >
                      Ask
                    </button>
                  </div>
                </div>
              </div>

              {/* AI Response Box */}
              {isAiLoading && (
                <div className="mt-6 flex items-center justify-center space-x-2 text-xs text-violet-400">
                  <div className="w-3.5 h-3.5 border-2 border-violet-400 border-t-transparent rounded-full animate-spin"></div>
                  <span>Generating tutor feedback...</span>
                </div>
              )}

              {aiResponse && (
                <div className="mt-4 p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-300 leading-relaxed overflow-y-auto max-h-80">
                  <div className="font-semibold text-violet-300 mb-1 flex items-center gap-1">
                    <Sparkles className="w-3 h-3" />
                    <span>Tutor Guidance:</span>
                  </div>
                  <div className="whitespace-pre-wrap font-sans text-[11px]">{aiResponse}</div>
                </div>
              )}
            </div>

            <div className="text-[10px] text-slate-500 text-center pt-3 border-t border-slate-800">
              Powered by Google Gemini server-side gateway
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
