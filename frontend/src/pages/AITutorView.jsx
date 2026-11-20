import React, { useState } from 'react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { Bot, Sparkles, Send, BookOpen, Lightbulb, Code2, Loader2, ArrowRight } from 'lucide-react';

export default function AITutorView({ onOpenTasks }) {
  const { user } = useAuth();
  const [question, setQuestion] = useState('');
  const [history, setHistory] = useState([
    {
      role: 'assistant',
      content: `Hello ${user?.profile?.display_name || 'Engineer'}! I am your AI learning tutor powered by Gemini 2.5 Flash. I can explain complex algorithmic trade-offs, break down system architectures, or provide pedagogical hints for your ${user?.profile?.career_goal || 'engineering'} track. What concept would you like to explore today?`
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);

  const sampleQuestions = [
    "Why is vectorized cosine similarity faster than explicit Python loops?",
    "How does gradient descent update weights in a binary classification model?",
    "Explain the event loop and microtask queue in modern JavaScript.",
    "What is the difference between __enter__ and __exit__ context managers in Python?"
  ];

  const handleSend = async (textToSend) => {
    const q = textToSend || question;
    if (!q.trim()) return;

    const userMessage = { role: 'user', content: q };
    setHistory(prev => [...prev, userMessage]);
    setQuestion('');
    setIsLoading(true);

    try {
      const res = await api.explainConcept({
        question: q,
        career_goal: user?.profile?.career_goal || 'AI/ML'
      });

      const assistantMessage = {
        role: 'assistant',
        content: res.explanation,
        source: res.source
      };
      setHistory(prev => [...prev, assistantMessage]);
    } catch (err) {
      console.error("AI error:", err);
      setHistory(prev => [...prev, {
        role: 'assistant',
        content: "I encountered an issue connecting to the AI Gateway. Please try again momentarily."
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-[calc(100vh-4rem)] max-w-5xl mx-auto w-full p-6 sm:p-8 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between pb-4 border-b border-white/5 shrink-0">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Bot className="w-6 h-6 text-violet-400" />
            <span>AI Learning Assistant</span>
            <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-violet-500/20 text-violet-300 border border-violet-500/30">
              Gemini 2.5 Flash
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Senior-level pedagogical explanations tailored to your active track ({user?.profile?.career_goal}).
          </p>
        </div>

        <button
          onClick={onOpenTasks}
          className="hidden sm:flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-indigo-600/20 text-indigo-300 border border-indigo-500/30 text-xs font-medium hover:bg-indigo-600/30 transition-colors"
        >
          <Code2 className="w-3.5 h-3.5" />
          <span>Practice in Coding Arena</span>
        </button>
      </div>

      {/* Suggested Prompts */}
      <div className="py-3 flex items-center space-x-2 overflow-x-auto shrink-0 no-scrollbar">
        <span className="text-[10px] uppercase font-mono text-slate-500 flex items-center gap-1 shrink-0">
          <Lightbulb className="w-3 h-3 text-amber-400" /> Suggestions:
        </span>
        {sampleQuestions.map((sq, i) => (
          <button
            key={i}
            onClick={() => handleSend(sq)}
            className="text-[11px] px-3 py-1 rounded-full bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-800 whitespace-nowrap transition-colors"
          >
            {sq}
          </button>
        ))}
      </div>

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 py-4 pr-2">
        {history.map((msg, idx) => (
          <div
            key={idx}
            className={`flex items-start space-x-3 text-xs ${
              msg.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            {msg.role === 'assistant' && (
              <div className="w-7 h-7 rounded-lg bg-violet-600/20 border border-violet-500/30 flex items-center justify-center text-violet-400 shrink-0 mt-0.5">
                <Bot className="w-4 h-4" />
              </div>
            )}
            <div
              className={`p-4 rounded-2xl max-w-2xl leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-indigo-600 text-white shadow-md'
                  : 'bg-slate-900 border border-slate-800 text-slate-200 shadow-sm'
              }`}
            >
              <div className="whitespace-pre-wrap">{msg.content}</div>
              {msg.source && (
                <div className="text-[9px] font-mono text-slate-500 mt-2 pt-2 border-t border-slate-800">
                  Engine: {msg.source}
                </div>
              )}
            </div>
            {msg.role === 'user' && (
              <div className="w-7 h-7 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold text-xs shrink-0 mt-0.5">
                {user?.profile?.display_name ? user.profile.display_name[0].toUpperCase() : 'U'}
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="flex items-center space-x-2 text-xs text-violet-400 p-2">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Consulting Gemini tutor...</span>
          </div>
        )}
      </div>

      {/* Input Bar */}
      <div className="pt-3 border-t border-white/5 shrink-0">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="flex items-center space-x-2"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a technical concept question..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 rounded-xl bg-slate-900 border border-slate-800 focus:border-violet-500 focus:outline-none text-xs text-white placeholder-slate-500"
          />
          <button
            type="submit"
            disabled={isLoading || !question.trim()}
            className="p-3 rounded-xl bg-violet-600 hover:bg-violet-500 text-white shadow-lg shadow-violet-600/25 transition-all disabled:opacity-50"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>
    </div>
  );
}
