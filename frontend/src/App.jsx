import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import LandingPage from './pages/LandingPage';
import AuthModal from './pages/AuthModal';
import OnboardingQuickStart from './pages/OnboardingQuickStart';
import OnboardingGuidedStart from './pages/OnboardingGuidedStart';
import Dashboard from './pages/Dashboard';
import RoadmapView from './pages/RoadmapView';
import TaskArena from './pages/TaskArena';
import ExperimentAnalytics from './pages/ExperimentAnalytics';
import AITutorView from './pages/AITutorView';
import ProfileSettings from './pages/ProfileSettings';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import ExperimentModal from './components/ExperimentModal';

function AppContent() {
  const { user, variant, token, onboardingCompleted, isLoading } = useAuth();
  
  // App views: 'dashboard', 'roadmap', 'tasks', 'experiment', 'ai-assistant', 'settings'
  const [currentView, setCurrentView] = useState('dashboard');
  
  // Modals & Navigation
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [isSignUpMode, setIsSignUpMode] = useState(true);
  const [isExperimentModalOpen, setIsExperimentModalOpen] = useState(false);
  const [isLandingExperimentOpen, setIsLandingExperimentOpen] = useState(false);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0B0F17] flex items-center justify-center text-slate-400">
        <div className="flex items-center space-x-3 text-xs">
          <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
          <span>Initializing SkillSprint AI workspace...</span>
        </div>
      </div>
    );
  }

  // Case 1: Unauthenticated Visitor
  if (!token) {
    if (isLandingExperimentOpen) {
      return (
        <div className="min-h-screen bg-[#0B0F17] flex flex-col">
          <header className="h-16 border-b border-white/10 px-6 flex items-center justify-between bg-slate-950/80">
            <button
              onClick={() => setIsLandingExperimentOpen(false)}
              className="text-xs font-semibold text-indigo-400 hover:text-indigo-300"
            >
              ← Back to Product Overview
            </button>
            <button
              onClick={() => {
                setIsLandingExperimentOpen(false);
                setIsSignUpMode(true);
                setIsAuthModalOpen(true);
              }}
              className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold"
            >
              Start Sprint
            </button>
          </header>
          <ExperimentAnalytics />
        </div>
      );
    }

    return (
      <>
        <LandingPage
          onGetStarted={(isSignUp) => {
            setIsSignUpMode(isSignUp);
            setIsAuthModalOpen(true);
          }}
          onExploreExperiment={() => setIsLandingExperimentOpen(true)}
        />
        <AuthModal
          isOpen={isAuthModalOpen}
          onClose={() => setIsAuthModalOpen(false)}
          initialIsSignUp={isSignUpMode}
        />
      </>
    );
  }

  // Case 2: Authenticated, but has not completed onboarding
  if (!onboardingCompleted) {
    const handleOnboardingComplete = () => {
      // Upon completing onboarding, take user immediately to Task 1 in the Coding Arena!
      setCurrentView('tasks');
    };

    if (variant === 'quick_start') {
      return <OnboardingQuickStart onComplete={handleOnboardingComplete} />;
    } else {
      return <OnboardingGuidedStart onComplete={handleOnboardingComplete} />;
    }
  }

  // Case 3: Fully Authenticated Student Workspace
  return (
    <div className="min-h-screen bg-[#0B0F17] text-slate-100 flex flex-col overflow-hidden">
      <Navbar onOpenExperimentModal={() => setIsExperimentModalOpen(true)} />
      
      <div className="flex-1 flex overflow-hidden">
        <Sidebar currentView={currentView} setCurrentView={setCurrentView} />

        <main className="flex-1 overflow-y-auto flex flex-col bg-[#0B0F17]">
          {currentView === 'dashboard' && (
            <Dashboard 
              onNavigateToTasks={() => setCurrentView('tasks')}
              onNavigateToRoadmap={() => setCurrentView('roadmap')}
              onNavigateToExperiment={() => setCurrentView('experiment')}
            />
          )}

          {currentView === 'roadmap' && (
            <RoadmapView 
              onStartChallenge={() => setCurrentView('tasks')}
            />
          )}

          {currentView === 'tasks' && <TaskArena />}

          {currentView === 'experiment' && <ExperimentAnalytics />}

          {currentView === 'ai-assistant' && (
            <AITutorView onOpenTasks={() => setCurrentView('tasks')} />
          )}

          {currentView === 'settings' && <ProfileSettings />}
        </main>
      </div>

      {/* Global Flagsmith Details Modal */}
      <ExperimentModal
        isOpen={isExperimentModalOpen}
        onClose={() => setIsExperimentModalOpen(false)}
        onNavigateToHub={() => setCurrentView('experiment')}
      />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
