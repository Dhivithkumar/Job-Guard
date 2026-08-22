import React from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  AlertTriangle,
  FileSearch,
  Brain,
  Link2
} from 'lucide-react';

export default function RiskResult({
  riskLevel,
  riskScore,
  summary,
  deterministicSignalsCount,
  deterministicScore,
  aiContextualRisk,
  sourceVerification
}) {
  const getBadgeStyle = () => {
    switch (riskLevel?.toUpperCase()) {
      case 'CRITICAL':
      case 'HIGH':
        return {
          cardBg: 'bg-rose-50/70 border-rose-200',
          badgeBg: 'bg-rose-100 text-rose-900 border-rose-200',
          icon: ShieldAlert,
          iconColor: 'text-rose-600',
          title: 'HIGH RISK DETECTED',
          barColor: 'bg-rose-600',
          scoreText: 'text-rose-700'
        };
      case 'MEDIUM':
        return {
          cardBg: 'bg-amber-50/70 border-amber-200',
          badgeBg: 'bg-amber-100 text-amber-900 border-amber-200',
          icon: AlertTriangle,
          iconColor: 'text-amber-600',
          title: 'MODERATE RISK DETECTED',
          barColor: 'bg-amber-500',
          scoreText: 'text-amber-700'
        };
      case 'LOW':
      default:
        return {
          cardBg: 'bg-emerald-50/70 border-emerald-200',
          badgeBg: 'bg-emerald-100 text-emerald-900 border-emerald-200',
          icon: ShieldCheck,
          iconColor: 'text-emerald-600',
          title: 'LOW RISK DETECTED',
          barColor: 'bg-emerald-600',
          scoreText: 'text-emerald-700'
        };
    }
  };

  const style = getBadgeStyle();
  const IconComponent = style.icon;

  const formatAiRisk = (risk) => {
    switch (risk?.toUpperCase()) {
      case 'HIGH':
        return { label: 'High Concern', class: 'text-rose-800 font-bold bg-rose-50 border-rose-200' };
      case 'MEDIUM':
        return { label: 'Moderate Concern', class: 'text-amber-800 font-bold bg-amber-50 border-amber-200' };
      case 'LOW':
        return { label: 'Low Concern', class: 'text-emerald-800 font-semibold bg-emerald-50 border-emerald-200' };
      default:
        return { label: 'AI Unavailable', class: 'text-slate-600 bg-slate-100 border-slate-200' };
    }
  };

  const formatSvStatus = (sv) => {
    if (!sv) return { label: 'No URL Detected', class: 'text-slate-500 bg-slate-100 border-slate-200' };
    switch (sv.overall_status) {
      case 'VERIFIED_CONSISTENT':
      case 'CONSISTENT':
        return { label: '✓ Consistent', class: 'text-emerald-800 font-semibold bg-emerald-50 border-emerald-200' };
      case 'CONCERNS_FOUND':
        return { label: '⚠ Concerns Found', class: 'text-rose-800 font-bold bg-rose-50 border-rose-200' };
      case 'COMPARISON_FAILED':
        return { label: '⚠ Comparison Failed', class: 'text-amber-800 font-semibold bg-amber-50 border-amber-200' };
      case 'SOURCE_ACCESS_FAILED':
        return { label: '⚠ Access Failed', class: 'text-slate-600 font-medium bg-slate-100 border-slate-200' };
      case 'SOURCE_NOT_FOUND':
        return { label: '⚠ Page Not Found', class: 'text-slate-600 font-medium bg-slate-100 border-slate-200' };
      case 'NOT_VERIFIED':
      case 'COULD_NOT_VERIFY':
      default:
        return { label: 'ℹ Not Verified', class: 'text-amber-800 font-semibold bg-amber-50 border-amber-200' };
    }
  };

  const aiRiskFormatted = formatAiRisk(aiContextualRisk);
  const svFormatted = formatSvStatus(sourceVerification);

  return (
    <div className={`saas-card p-6 sm:p-7 border ${style.cardBg} space-y-6 animate-fade-in`}>
      {/* Header Badge & Numerical Score */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6 pb-6 border-b border-slate-200/80">
        <div className="flex items-start gap-4">
          <div className="p-3.5 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-center flex-shrink-0">
            <IconComponent className={`w-8 h-8 ${style.iconColor}`} />
          </div>
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold font-mono uppercase tracking-wider border ${style.badgeBg}`}>
                {style.title}
              </span>
            </div>
            <p className="text-slate-800 text-sm sm:text-base font-medium leading-snug pt-1">
              {summary}
            </p>
          </div>
        </div>

        {/* Combined Risk Score Display */}
        <div className="flex sm:flex-col items-baseline sm:items-end justify-between sm:justify-start gap-1 flex-shrink-0 bg-white p-4 rounded-xl border border-slate-200 shadow-sm min-w-[140px]">
          <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
            Risk Score
          </span>
          <div className="flex items-baseline gap-1">
            <span className={`text-4xl font-black font-mono tracking-tight ${style.scoreText}`}>
              {riskScore}
            </span>
            <span className="text-slate-400 font-semibold text-sm">/ 100</span>
          </div>
        </div>
      </div>

      {/* Progress Scale */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
          <span>0 SAFE</span>
          <span>35 MEDIUM</span>
          <span>70 HIGH</span>
          <span>100 CRITICAL</span>
        </div>
        <div className="w-full bg-slate-200/80 h-3 rounded-full overflow-hidden p-0.5 border border-slate-200">
          <div
            className={`h-full rounded-full transition-all duration-500 ${style.barColor}`}
            style={{ width: `${Math.max(riskScore, 4)}%` }}
          />
        </div>
      </div>

      {/* Explainable Risk Breakdown */}
      <div className="pt-2">
        <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">
          Explainable Risk Breakdown
        </h4>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {/* Card 1: Deterministic Signals */}
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                <FileSearch className="w-4 h-4 text-blue-600" />
                Rule Engine
              </span>
              <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-slate-100 border border-slate-200 text-slate-700">
                {deterministicScore} pts
              </span>
            </div>
            <div className="pt-1">
              <div className="text-sm font-bold text-slate-900">
                {deterministicSignalsCount > 0
                  ? `${deterministicSignalsCount} Red Flag Signal${deterministicSignalsCount > 1 ? 's' : ''}`
                  : '0 Red Flags Triggered'}
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Deterministic regex rules
              </p>
            </div>
          </div>

          {/* Card 2: AI Contextual Analysis */}
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                <Brain className="w-4 h-4 text-indigo-600" />
                AI Context
              </span>
              <span className={`text-[11px] font-bold px-2 py-0.5 rounded border ${aiRiskFormatted.class}`}>
                {aiRiskFormatted.label}
              </span>
            </div>
            <div className="pt-1">
              <div className="text-sm font-bold text-slate-900">
                Linguistic & Intent AI
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Context trap & urgency analysis
              </p>
            </div>
          </div>

          {/* Card 3: Source Verification */}
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider flex items-center gap-1.5">
                <Link2 className="w-4 h-4 text-emerald-600" />
                Source Check
              </span>
              <span className={`text-[11px] font-bold px-2 py-0.5 rounded border ${svFormatted.class}`}>
                {svFormatted.label}
              </span>
            </div>
            <div className="pt-1">
              <div className="text-sm font-bold text-slate-900">
                Webpage Evidence
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Message claims vs linked page
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
