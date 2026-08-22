import React from 'react';
import { AlertCircle, FileText, CheckCircle2 } from 'lucide-react';

export default function SignalCard({ signals }) {
  if (!signals || signals.length === 0) {
    return (
      <div className="saas-card p-6 text-center space-y-2">
        <CheckCircle2 className="w-8 h-8 text-emerald-600 mx-auto" />
        <div className="text-xs font-bold text-slate-400 uppercase tracking-wider">
          Rule Engine Scanner
        </div>
        <h3 className="text-slate-900 font-bold text-sm">No explicit red-flag patterns detected</h3>
        <p className="text-slate-500 text-xs max-w-md mx-auto">
          The rule-based scanner found no standard scam keywords, financial payment requests, or suspicious channel triggers.
        </p>
      </div>
    );
  }

  const getSeverityBadge = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'HIGH':
        return 'bg-rose-100 text-rose-800 border-rose-200';
      case 'MEDIUM':
        return 'bg-amber-100 text-amber-900 border-amber-200';
      case 'LOW':
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  const formatSignalTitle = (type) => {
    return type
      .replace(/_/g, ' ')
      .toLowerCase()
      .replace(/\b\w/g, (c) => c.toUpperCase());
  };

  return (
    <div className="saas-card p-6 space-y-4 animate-fade-in">
      <div className="flex items-center justify-between">
        <div className="space-y-0.5">
          <div className="text-xs font-bold text-slate-500 uppercase tracking-wider">
            Rule Engine Scanner
          </div>
          <h3 className="text-base font-bold text-slate-900 tracking-wide flex items-center gap-2">
            <AlertCircle className="w-5 h-5 text-amber-600" />
            Detected Red-Flag Signals ({signals.length})
          </h3>
        </div>
        <span className="text-xs text-slate-400 font-mono">Rule-Based Evidence</span>
      </div>

      <div className="space-y-3">
        {signals.map((sig, idx) => (
          <div
            key={idx}
            className="saas-subcard p-4 space-y-2.5 transition-all hover:border-slate-300"
          >
            <div className="flex items-center justify-between gap-3">
              <span className="font-bold text-slate-900 text-sm">
                {formatSignalTitle(sig.type)}
              </span>
              <span
                className={`text-[11px] font-bold font-mono px-2.5 py-0.5 rounded-full border ${getSeverityBadge(
                  sig.severity
                )}`}
              >
                {sig.severity}
              </span>
            </div>

            {sig.description && (
              <p className="text-slate-600 text-xs leading-relaxed">
                {sig.description}
              </p>
            )}

            {sig.evidence && (
              <div className="saas-evidence p-3 flex items-start gap-2 text-xs font-mono text-slate-800 mt-2">
                <FileText className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                <div>
                  <span className="text-slate-500 font-sans text-[11px] block font-semibold">
                    Evidence from message:
                  </span>
                  <span className="italic font-mono">"{sig.evidence}"</span>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
