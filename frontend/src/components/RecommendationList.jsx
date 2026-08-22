import React from 'react';
import { ShieldCheck, CheckCircle2 } from 'lucide-react';

export default function RecommendationList({ recommendations }) {
  if (!recommendations || recommendations.length === 0) return null;

  return (
    <div className="saas-card p-6 space-y-4">
      <div className="flex items-center gap-2 text-blue-600">
        <ShieldCheck className="w-5 h-5 text-blue-600" />
        <h3 className="text-base font-bold text-slate-900 tracking-wide">
          What You Should Do
        </h3>
      </div>

      <div className="space-y-2.5">
        {recommendations.map((rec, idx) => (
          <div
            key={idx}
            className="flex items-start gap-3 saas-subcard p-4 transition-all hover:border-slate-300"
          >
            <span className="text-xs font-mono font-bold text-blue-600 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded-md flex-shrink-0 mt-0.5">
              0{idx + 1}
            </span>
            <p className="text-slate-800 text-sm leading-relaxed font-sans font-medium">
              {rec}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
