import React from 'react';
import {
  Link2,
  ExternalLink,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  ShieldAlert,
  ShieldCheck,
  Info,
  Check,
  X
} from 'lucide-react';

export default function SourceVerificationCard({ verification }) {
  if (!verification) return null;

  const {
    source_url,
    page_title,
    organization,
    recruitment,
    selection_claim,
    payment,
    contact,
    overall_status,
    concerns,
    explanation,
    recommendations
  } = verification;

  // Clean URL truncation for display
  const formatDisplayUrl = (rawUrl) => {
    try {
      const urlObj = new URL(rawUrl);
      const displayStr = urlObj.hostname + urlObj.pathname;
      return displayStr.length > 45 ? displayStr.slice(0, 43) + '...' : displayStr;
    } catch {
      return rawUrl.length > 45 ? rawUrl.slice(0, 43) + '...' : rawUrl;
    }
  };

  const getOverallBadge = () => {
    switch (overall_status) {
      case 'VERIFIED_CONSISTENT':
      case 'CONSISTENT':
        return {
          bg: 'bg-emerald-50 border-emerald-200 text-emerald-900',
          icon: ShieldCheck,
          text: '✓ CONSISTENT'
        };
      case 'CONCERNS_FOUND':
        return {
          bg: 'bg-rose-50 border-rose-200 text-rose-900',
          icon: ShieldAlert,
          text: '⚠ CONCERNS FOUND'
        };
      case 'COMPARISON_FAILED':
        return {
          bg: 'bg-amber-50 border-amber-200 text-amber-900',
          icon: AlertTriangle,
          text: '⚠ COMPARISON FAILED'
        };
      case 'SOURCE_ACCESS_FAILED':
        return {
          bg: 'bg-slate-100 border-slate-200 text-slate-700',
          icon: Info,
          text: '⚠ SOURCE ACCESS FAILED'
        };
      case 'SOURCE_NOT_FOUND':
        return {
          bg: 'bg-slate-100 border-slate-200 text-slate-700',
          icon: Info,
          text: '⚠ SOURCE NOT FOUND'
        };
      case 'NOT_VERIFIED':
      case 'COULD_NOT_VERIFY':
      default:
        return {
          bg: 'bg-amber-50 border-amber-200 text-amber-900',
          icon: Info,
          text: 'ℹ NOT VERIFIED'
        };
    }
  };

  const overallStyle = getOverallBadge();
  const OverallIcon = overallStyle.icon;

  const aspects = [
    { key: 'organization', title: 'ORGANIZATION', data: organization },
    { key: 'recruitment', title: 'RECRUITMENT CLAIM', data: recruitment },
    { key: 'selection', title: 'SELECTION CLAIM', data: selection_claim },
    { key: 'payment', title: 'PAYMENT DETAILS', data: payment },
    { key: 'contact', title: 'CONTACT INFORMATION', data: contact }
  ];

  const getAspectBadge = (status) => {
    switch (status?.toUpperCase()) {
      case 'MATCH':
        return {
          bg: 'bg-emerald-50 border-emerald-200 text-emerald-800',
          icon: CheckCircle2,
          text: '✓ Match'
        };
      case 'MISMATCH':
        return {
          bg: 'bg-rose-50 border-rose-200 text-rose-800',
          icon: X,
          text: '× Mismatch'
        };
      case 'NOT_VERIFIED':
      default:
        return {
          bg: 'bg-slate-100 border-slate-200 text-slate-600',
          icon: HelpCircle,
          text: '! Not verified'
        };
    }
  };

  const renderStatusDisclaimer = () => {
    switch (overall_status) {
      case 'COMPARISON_FAILED':
        return (
          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3 text-xs text-amber-900">
            <Info className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
            <p className="leading-relaxed font-medium">
              Source content was retrieved, but AI comparison could not be completed. Message claims extracted above are preserved from your input text. This does not by itself prove that the message is fraudulent.
            </p>
          </div>
        );
      case 'SOURCE_ACCESS_FAILED':
        return (
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 flex items-start gap-3 text-xs text-slate-700">
            <Info className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              The linked source webpage requires authentication or could not be accessed. Verify the link directly in an official browser window.
            </p>
          </div>
        );
      case 'SOURCE_NOT_FOUND':
        return (
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 flex items-start gap-3 text-xs text-slate-700">
            <Info className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              The linked webpage was not found (HTTP 404). Please double check the link URL.
            </p>
          </div>
        );
      case 'NOT_VERIFIED':
      case 'COULD_NOT_VERIFY':
        return (
          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3 text-xs text-amber-900">
            <Info className="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              The webpage was accessed, but contained insufficient evidence to verify or reject the message claims. This does not by itself prove that the message is fraudulent.
            </p>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="saas-card p-6 sm:p-7 space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-200">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-blue-600 text-xs font-mono font-bold uppercase tracking-wider">
            <Link2 className="w-4 h-4" />
            AUTOMATIC SOURCE VERIFICATION
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-700 font-mono">
            <span className="text-slate-500 font-sans text-xs flex-shrink-0">Source URL:</span>
            <span className="text-slate-900 font-semibold truncate max-w-[240px] sm:max-w-[340px]">
              {formatDisplayUrl(source_url)}
            </span>
            <a
              href={source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="px-2.5 py-1 rounded-md bg-blue-50 border border-blue-200 text-blue-700 hover:bg-blue-100 text-xs font-sans inline-flex items-center gap-1 font-semibold transition-all flex-shrink-0"
            >
              Open Source
              <ExternalLink className="w-3 h-3 flex-shrink-0" />
            </a>
          </div>
          {page_title && (
            <p className="text-xs text-slate-500 italic">"{page_title}"</p>
          )}
        </div>

        {/* Overall Status Badge */}
        <div className="flex-shrink-0">
          <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl border font-bold text-xs tracking-wider uppercase ${overallStyle.bg}`}>
            <OverallIcon className="w-4 h-4" />
            {overallStyle.text}
          </div>
        </div>
      </div>

      {/* Status Disclaimer Banner */}
      {renderStatusDisclaimer()}

      {/* Claims Breakdown Grid */}
      <div className="space-y-4">
        <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider">
          Message Claims vs. Linked Webpage Evidence
        </h4>

        <div className="grid grid-cols-1 gap-3">
          {aspects.map(({ key, title, data }) => {
            if (!data) return null;
            const badge = getAspectBadge(data.status);
            const AspectIcon = badge.icon;

            return (
              <div
                key={key}
                className="saas-subcard p-4 space-y-2.5 transition-all hover:border-slate-300"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-slate-800 tracking-wide">
                    {title}
                  </span>
                  <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md border text-[11px] font-bold ${badge.bg}`}>
                    <AspectIcon className="w-3.5 h-3.5 flex-shrink-0" />
                    {badge.text}
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs font-sans">
                  <div className="bg-white p-3 rounded-lg border border-slate-200 space-y-1">
                    <span className="text-[10px] text-slate-400 uppercase font-bold block tracking-wider">Message Claim:</span>
                    <p className="text-slate-900 font-medium">{data.message_claim || 'No explicit information found'}</p>
                  </div>
                  <div className="bg-white p-3 rounded-lg border border-slate-200 space-y-1">
                    <span className="text-[10px] text-slate-400 uppercase font-bold block tracking-wider">Source Evidence:</span>
                    <p className="text-slate-700 italic">{data.source_evidence || 'No matching evidence found'}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Why This Matters */}
      {(explanation || (concerns && concerns.length > 0)) && (
        <div className="saas-subcard p-4 space-y-2">
          <div className="flex items-center gap-2 text-slate-800 font-bold text-xs uppercase tracking-wider">
            <Info className="w-4 h-4 text-blue-600" />
            WHY THIS MATTERS
          </div>
          <p className="text-slate-700 text-xs sm:text-sm leading-relaxed font-sans">
            {explanation}
          </p>
          {concerns && concerns.length > 0 && (
            <ul className="space-y-1 pt-2 border-t border-slate-200">
              {concerns.map((concern, idx) => (
                <li key={idx} className="flex items-start gap-2 text-xs text-rose-800 font-medium">
                  <span className="text-rose-600 font-bold">•</span>
                  <span>{concern}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {/* Actionable Recommendations */}
      {recommendations && recommendations.length > 0 && (
        <div className="space-y-3 pt-1">
          <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wider">
            WHAT SHOULD I DO?
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-xs">
            {recommendations.map((rec, i) => (
              <div
                key={i}
                className="flex items-start gap-2.5 p-3.5 rounded-xl bg-white border border-slate-200 text-slate-800 font-medium shadow-xs"
              >
                <Check className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                <span>{rec}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
