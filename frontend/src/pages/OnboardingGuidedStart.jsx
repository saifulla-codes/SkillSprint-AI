import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api/client';
import { 
  Cpu, 
  Database, 
  Globe, 
  Code2, 
  ArrowRight, 
  ArrowLeft, 
  CheckCircle2, 
  Split, 
  Clock, 
  BookOpen, 
  Target 
} from 'lucide-react';

export default function OnboardingGuidedStart({ onComplete }) {
  const { markOnboardingDone, updateUserProfile, refreshUser } = useAuth();
  const [currentStep, setCurrentStep] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form states
  const [careerGoal, setCareerGoal] = useState('AI/ML');
  const [experienceLevel, setExperienceLevel] = useState('Beginner');
  const [codingYears, setCodingYears] = useState('<1');
  const [selectedTech, setSelectedTech] = useState(['Python']);
  const [learningStyle, setLearningStyle] = useState('hands_on');
  const [dailyMinutes, setDailyMinutes] = useState(25);
  const [weeklyHours] = useState(5);

  useEffect(() => {
    // Log idempotent exposure event to Variant B
    api.logExposure({ step: 'onboarding_view', metadata: { variant: 'guided_start' } }).catch(console.error);
  }, []);

  const tracks = [
    { id: "AI/ML", title: "AI & Machine Learning", icon: Cpu, desc: "Neural networks, vector embeddings, and LLMs" },
    { id: "Data Science", title: "Data Science & Statistics", icon: Database, desc: "Statistical modeling, exploratory EDA, and inference" },
    { id: "Web Development", title: "Full-Stack Web Systems", icon: Globe, desc: "Modern React 19, event loop, and REST APIs" },
    { id: "Python Development", title: "Python Systems Developer", icon: Code2, desc: "Protocols, asyncio concurrency, and architecture" }
  ];

  const techOptions = ["Python", "JavaScript", "SQL", "Git", "PyTorch", "React", "Docker", "NumPy"];

  const toggleTech = (tech) => {
    if (selectedTech.includes(tech)) {
      setSelectedTech(selectedTech.filter(t => t !== tech));
    } else {
      setSelectedTech([...selectedTech, tech]);
    }
  };

  const handleFinish = async () => {
    setIsSubmitting(true);
    try {
      const res = await api.guidedStart({
        career_goal: careerGoal,
        experience_level: experienceLevel,
        coding_experience_years: codingYears,
        familiar_technologies: selectedTech,
        preferred_learning_style: learningStyle,
        daily_goal_minutes: dailyMinutes,
        weekly_hours_commitment: weeklyHours
      });
      if (updateUserProfile) {
        updateUserProfile({
          career_goal: careerGoal,
          experience_level: experienceLevel,
          daily_goal_minutes: dailyMinutes
        });
      }
      if (refreshUser) {
        refreshUser().catch(console.error);
      }
      markOnboardingDone();
      onComplete(res);
    } catch (err) {
      console.error("Guided start error:", err);
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0F17] flex items-center justify-center p-6 text-slate-100">
      <div className="w-full max-w-2xl">
        {/* Flagsmith Variant Identifier Banner */}
        <div className="flex items-center justify-between p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-300 mb-6">
          <div className="flex items-center space-x-2">
            <Split className="w-4 h-4 text-emerald-400" />
            <span className="font-semibold">Flagsmith Experiment: Variant B (Guided Start)</span>
          </div>
          <span className="text-[11px] font-mono text-emerald-400/80">Diagnostic Calibration Mode</span>
        </div>

        <div className="p-8 rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl">
          {/* Progress Indicator */}
          <div className="flex items-center justify-between mb-6 pb-4 border-b border-slate-800">
            <div className="flex items-center space-x-2">
              <span className="w-6 h-6 rounded-full bg-indigo-600 text-white flex items-center justify-center text-xs font-bold font-mono">
                {currentStep}
              </span>
              <span className="text-xs font-semibold text-slate-300">
                {currentStep === 1 && "Step 1 of 3: Primary Career Direction"}
                {currentStep === 2 && "Step 2 of 3: Technical Background Diagnostic"}
                {currentStep === 3 && "Step 3 of 3: Schedule Calibration & Roadmap"}
              </span>
            </div>
            <span className="text-[11px] font-mono text-slate-500">{Math.round((currentStep / 3) * 100)}% Complete</span>
          </div>

          {/* STEP 1: CAREER GOAL */}
          {currentStep === 1 && (
            <div>
              <h2 className="text-xl sm:text-2xl font-bold text-white mb-2 tracking-tight">
                What career trajectory are you training for?
              </h2>
              <p className="text-xs text-slate-400 mb-6">
                Your curriculum milestones and coding challenges will be mathematically calibrated to this discipline.
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-6">
                {tracks.map((t) => {
                  const Icon = t.icon;
                  const isSelected = careerGoal === t.id;
                  return (
                    <div
                      key={t.id}
                      onClick={() => setCareerGoal(t.id)}
                      className={`p-4 rounded-xl border cursor-pointer transition-all ${
                        isSelected 
                          ? 'bg-indigo-600/15 border-indigo-500 text-white shadow-lg shadow-indigo-500/10'
                          : 'bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <Icon className={`w-5 h-5 ${isSelected ? 'text-indigo-400' : 'text-slate-400'}`} />
                        {isSelected && <CheckCircle2 className="w-4 h-4 text-indigo-400" />}
                      </div>
                      <h4 className="text-sm font-semibold mb-1">{t.title}</h4>
                      <p className="text-[11px] text-slate-400">{t.desc}</p>
                    </div>
                  );
                })}
              </div>

              <button
                onClick={() => setCurrentStep(2)}
                className="w-full py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs flex items-center justify-center space-x-2 transition-all shadow-lg shadow-indigo-600/25"
              >
                <span>Continue to Background Assessment</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )}

          {/* STEP 2: SKILL ASSESSMENT */}
          {currentStep === 2 && (
            <div>
              <h2 className="text-xl sm:text-2xl font-bold text-white mb-2 tracking-tight">
                Assess your current baseline
              </h2>
              <p className="text-xs text-slate-400 mb-5">
                We calibrate task complexity to ensure you don't waste time on concepts you've already mastered.
              </p>

              {/* Experience Level */}
              <div className="mb-5">
                <label className="block text-xs font-medium text-slate-300 mb-2">Self-reported skill tier</label>
                <div className="grid grid-cols-3 gap-2">
                  {['Beginner', 'Intermediate', 'Advanced'].map((lvl) => (
                    <button
                      key={lvl}
                      type="button"
                      onClick={() => setExperienceLevel(lvl)}
                      className={`py-2 px-3 rounded-lg text-xs font-semibold border transition-all ${
                        experienceLevel === lvl 
                          ? 'bg-indigo-600 text-white border-indigo-500 shadow-md'
                          : 'bg-slate-950/60 text-slate-400 border-slate-800 hover:border-slate-700'
                      }`}
                    >
                      {lvl}
                    </button>
                  ))}
                </div>
              </div>

              {/* Years Coding */}
              <div className="mb-5">
                <label className="block text-xs font-medium text-slate-300 mb-2">Years of active coding</label>
                <div className="grid grid-cols-4 gap-2">
                  {['0 (Newbie)', '< 1 Year', '1–3 Years', '3+ Years'].map((yr) => (
                    <button
                      key={yr}
                      type="button"
                      onClick={() => setCodingYears(yr.split(' ')[0])}
                      className={`py-2 px-2 text-center rounded-lg text-[11px] font-medium border transition-all ${
                        codingYears === yr.split(' ')[0]
                          ? 'bg-indigo-600/20 text-indigo-300 border-indigo-500'
                          : 'bg-slate-950/60 text-slate-400 border-slate-800'
                      }`}
                    >
                      {yr}
                    </button>
                  ))}
                </div>
              </div>

              {/* Technologies Familiarity */}
              <div className="mb-6">
                <label className="block text-xs font-medium text-slate-300 mb-2">Technologies you have touched</label>
                <div className="flex flex-wrap gap-2">
                  {techOptions.map((t) => {
                    const isSelected = selectedTech.includes(t);
                    return (
                      <button
                        key={t}
                        type="button"
                        onClick={() => toggleTech(t)}
                        className={`text-xs px-3 py-1.5 rounded-lg border transition-all ${
                          isSelected
                            ? 'bg-indigo-600/20 text-indigo-300 border-indigo-500'
                            : 'bg-slate-950/60 text-slate-400 border-slate-800 hover:border-slate-700'
                        }`}
                      >
                        {t} {isSelected && '✓'}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex items-center space-x-3">
                <button
                  onClick={() => setCurrentStep(1)}
                  className="px-4 py-3 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 hover:text-white text-xs font-semibold flex items-center space-x-1.5 transition-colors"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Back</span>
                </button>
                <button
                  onClick={() => setCurrentStep(3)}
                  className="flex-1 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs flex items-center justify-center space-x-2 transition-all shadow-lg shadow-indigo-600/25"
                >
                  <span>Set Schedule & Commitment</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}

          {/* STEP 3: COMMITMENT & CUSTOM ROADMAP */}
          {currentStep === 3 && (
            <div>
              <h2 className="text-xl sm:text-2xl font-bold text-white mb-2 tracking-tight">
                Sprint cadence & commitment
              </h2>
              <p className="text-xs text-slate-400 mb-5">
                Consistency is the primary predictor of engineering success. Set a sustainable daily pace.
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
                {/* Daily Goal */}
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                  <div className="flex items-center space-x-2 text-indigo-400 text-xs font-semibold mb-3">
                    <Clock className="w-4 h-4" />
                    <span>Daily Target Sprint Time</span>
                  </div>
                  <div className="flex items-center justify-between">
                    {[15, 25, 45].map((mins) => (
                      <button
                        key={mins}
                        type="button"
                        onClick={() => setDailyMinutes(mins)}
                        className={`px-3 py-2 rounded-lg text-xs font-semibold border ${
                          dailyMinutes === mins
                            ? 'bg-indigo-600 text-white border-indigo-500'
                            : 'bg-slate-900 text-slate-400 border-slate-800'
                        }`}
                      >
                        {mins} Mins
                      </button>
                    ))}
                  </div>
                </div>

                {/* Learning Style */}
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                  <div className="flex items-center space-x-2 text-indigo-400 text-xs font-semibold mb-3">
                    <BookOpen className="w-4 h-4" />
                    <span>Preferred Learning Style</span>
                  </div>
                  <div className="space-y-1.5">
                    {[
                      { id: 'hands_on', label: '80% Code / 20% Theory' },
                      { id: 'balanced', label: '50% Architecture / 50% Practice' }
                    ].map((s) => (
                      <button
                        key={s.id}
                        type="button"
                        onClick={() => setLearningStyle(s.id)}
                        className={`w-full text-left px-3 py-1.5 rounded-lg text-xs font-medium border ${
                          learningStyle === s.id
                            ? 'bg-indigo-600/20 text-indigo-300 border-indigo-500'
                            : 'bg-slate-900 text-slate-400 border-slate-800'
                        }`}
                      >
                        {s.label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Personalized Roadmap Preview Badge */}
              <div className="p-4 rounded-xl bg-indigo-950/40 border border-indigo-500/30 mb-6 text-xs">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-white flex items-center gap-1.5">
                    <Target className="w-4 h-4 text-emerald-400" />
                    Tailored Roadmap Ready
                  </span>
                  <span className="text-[10px] font-mono text-indigo-300">Calibrated for {experienceLevel}</span>
                </div>
                <p className="text-slate-300 leading-relaxed text-[11px]">
                  4 Structured milestones configured for <strong>{careerGoal}</strong> with {dailyMinutes} mins/day commitment. 
                  Recommended starting point: <strong className="text-indigo-300">Task 1 (Vectorized Dot Product & Cosine Similarity)</strong>.
                </p>
              </div>

              <div className="flex items-center space-x-3">
                <button
                  onClick={() => setCurrentStep(2)}
                  className="px-4 py-3 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 hover:text-white text-xs font-semibold flex items-center space-x-1.5 transition-colors"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Back</span>
                </button>
                <button
                  onClick={handleFinish}
                  disabled={isSubmitting}
                  className="flex-1 py-3.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-semibold text-xs sm:text-sm shadow-xl shadow-emerald-600/25 flex items-center justify-center space-x-2 transition-all disabled:opacity-50"
                >
                  <span>{isSubmitting ? 'Finalizing Roadmap...' : 'Launch Sprint & Begin Task 1'}</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
