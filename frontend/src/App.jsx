import React, { useState } from 'react';
import { Shield, HelpCircle, ArrowLeft, RefreshCw, AlertTriangle, Link2, CheckCircle2 } from 'lucide-react';
import MessageInput from './components/MessageInput';
import RiskResult from './components/RiskResult';
import SignalCard from './components/SignalCard';
import RecommendationList from './components/RecommendationList';
import SourceVerificationCard from './components/SourceVerificationCard';

export default function App() {
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handleAnalyze = async () => {
    const trimmed = message.trim();
    if (!trimmed) {
      setError('Please enter a recruitment message to analyze.');
      return;
    }

    if (trimmed.length > 5000) {
      setError('Message exceeds the maximum limit of 5,000 characters.');
      return;
    }

    setError(null);
    setIsLoading(true);

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: trimmed }),
      });

      if (!response.ok) {
        if (response.status === 422) {
          const errData = await response.json();
          throw new Error(errData.detail || 'Invalid input message.');
        }
        throw new Error("We couldn't analyze this message right now. Please try again.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      console.error('Analysis error:', err);
      setError(err.message || "We couldn't analyze this message right now. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = () => {
    setMessage('');
    setError(null);
    setResult(null);
  };

  const handleReset = () => {
    setMessage('');
    setResult(null);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 selection:bg-blue-500 selection:text-white font-sans antialiased pb-20">
      {/* Sticky Clean Header Navigation */}
      <nav className="bg-white/90 backdrop-blur-md border-b border-slate-200 sticky top-0 z-30 shadow-xs">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center">
              <Shield className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <span className="font-black text-slate-900 text-lg tracking-tight">JobGuard</span>
              <p className="text-xs text-slate-500 hidden sm:block">Explainable AI Job Scam Detector</p>
            </div>
          </div>

          {result && (
            <button
              onClick={handleReset}
              className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-xl text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 border border-slate-200 transition-all"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              Analyze Another Message
            </button>
          )}
        </div>
      </nav>

      {/* Main Container */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 pt-8 sm:pt-10 space-y-8">
        {/* Content View Flow */}
        {!result ? (
          /* INPUT STATE */
          <div className="space-y-6">
            {/* Hero Header */}
            <div className="text-center space-y-2.5 max-w-2xl mx-auto">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 border border-blue-200 text-blue-700 text-xs font-bold font-mono uppercase tracking-wider">
                <Shield className="w-3.5 h-3.5 text-blue-600" />
                Explainable AI Security
              </div>
              <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight">
                Check before you trust.
              </h1>
              <p className="text-slate-600 text-sm sm:text-base leading-relaxed">
                Analyze recruitment messages using rule-based signals, AI reasoning, and automatic source verification.
              </p>
            </div>

            {/* Input Component */}
            <MessageInput
              message={message}
              setMessage={setMessage}
              onAnalyze={handleAnalyze}
              onClear={handleClear}
              isLoading={isLoading}
              error={error}
            />

            {/* Quick Sample Prompts */}
            <div className="saas-card p-5 space-y-3">
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block">
                Try Sample Messages:
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
                <button
                  onClick={() => {
                    setMessage("URGENT! 100% selection guaranteed for Data Entry role. Pay registration fee of ₹2,999 today only to claim your confirmed job slot immediately.");
                    setError(null);
                  }}
                  className="text-left p-3.5 rounded-xl bg-rose-50 hover:bg-rose-100/80 border border-rose-200 text-rose-900 transition-all font-sans"
                >
                  <span className="font-bold text-rose-700 block mb-0.5 flex items-center gap-1">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    High Risk Scam
                  </span>
                  "Pay ₹2,999 registration fee for guaranteed selection..."
                </button>

                <button
                  onClick={() => {
                    setMessage("Congratulations! Your application has been approved for Government Recruitment 2026. You have been selected without an interview. Pay ₹1,499 for final registration: https://sbi.co.in/web/careers/current-openings");
                    setError(null);
                  }}
                  className="text-left p-3.5 rounded-xl bg-blue-50 hover:bg-blue-100/80 border border-blue-200 text-blue-900 transition-all font-sans"
                >
                  <span className="font-bold text-blue-700 block mb-0.5 flex items-center gap-1">
                    <Link2 className="w-3.5 h-3.5" />
                    URL Source Verification
                  </span>
                  "Selected for Government Recruitment. Verify link..."
                </button>

                <button
                  onClick={() => {
                    setMessage("Dear Candidate, Thank you for applying for the Senior Software Developer position at Acme Corp. We would like to schedule a technical interview next Tuesday at 3:00 PM. Please confirm your availability.");
                    setError(null);
                  }}
                  className="text-left p-3.5 rounded-xl bg-emerald-50 hover:bg-emerald-100/80 border border-emerald-200 text-emerald-900 transition-all font-sans"
                >
                  <span className="font-bold text-emerald-700 block mb-0.5 flex items-center gap-1">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Legitimate Interview
                  </span>
                  "Thank you for applying for Senior Developer at Acme Corp..."
                </button>
              </div>
            </div>
          </div>
        ) : (
          /* RESULTS STATE */
          <div className="space-y-6">
            {/* Top Action Bar */}
            <div className="flex items-center justify-between">
              <button
                onClick={handleReset}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold text-slate-700 hover:text-slate-900 bg-white hover:bg-slate-100 border border-slate-200 transition-all shadow-xs"
              >
                <ArrowLeft className="w-4 h-4" />
                Analyze Another Message
              </button>

              <button
                onClick={handleReset}
                className="inline-flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-800 transition-colors font-medium"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Reset Form
              </button>
            </div>

            {/* Risk Assessment Card */}
            <RiskResult
              riskLevel={result.risk_level}
              riskScore={result.risk_score}
              summary={result.summary}
              deterministicSignalsCount={result.deterministic_signals_count}
              deterministicScore={result.deterministic_score}
              aiContextualRisk={result.ai_contextual_risk}
              sourceVerification={result.source_verification}
            />

            {/* Detected Red Flags */}
            <SignalCard signals={result.signals} />

            {/* Automatic Source Verification (Only rendered when URL exists) */}
            {result.source_verification && (
              <SourceVerificationCard verification={result.source_verification} />
            )}

            {/* Why This Message Is Risky */}
            {result.explanation && (
              <div className="saas-card p-6 space-y-3">
                <div className="flex items-center gap-2 text-slate-900">
                  <HelpCircle className="w-5 h-5 text-blue-600" />
                  <h3 className="text-base font-bold text-slate-900 tracking-wide">
                    Why This Message Is Risky
                  </h3>
                </div>
                <div className="saas-subcard p-4">
                  <p className="text-slate-800 text-sm leading-relaxed font-sans font-medium">
                    {result.explanation}
                  </p>
                </div>
              </div>
            )}

            {/* Recommendations */}
            <RecommendationList recommendations={result.recommendations} />

            {/* Bottom Reset Action */}
            <div className="pt-4 text-center">
              <button
                onClick={handleReset}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all shadow-xs"
              >
                <ArrowLeft className="w-4 h-4" />
                Analyze Another Message
              </button>
            </div>
          </div>
        )}

        {/* Product Footer & Trust Note */}
        <footer className="pt-10 text-center text-xs text-slate-500 border-t border-slate-200 space-y-1">
          <p className="font-semibold text-slate-600">JobGuard — Explainable AI Job Scam Detector</p>
          <p className="text-slate-500">
            JobGuard provides AI-assisted risk assessment. It does not replace official recruitment verification.
          </p>
        </footer>
      </main>
    </div>
  );
}
