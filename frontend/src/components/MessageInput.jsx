import React from 'react';
import { ShieldAlert, Send, RotateCcw, FileText } from 'lucide-react';

const MAX_CHARS = 5000;

export default function MessageInput({
  message,
  setMessage,
  onAnalyze,
  onClear,
  isLoading,
  error
}) {
  const charCount = message.length;
  const isOverLimit = charCount > MAX_CHARS;

  const handleSubmit = (e) => {
    e.preventDefault();
    onAnalyze();
  };

  return (
    <div className="saas-card p-6 sm:p-7 space-y-4">
      <div className="flex items-center justify-between">
        <label className="text-xs font-bold tracking-wider text-slate-500 uppercase flex items-center gap-2">
          <FileText className="w-4 h-4 text-blue-600" />
          Recruitment Message Text
        </label>
        <span
          className={`text-xs font-mono px-2.5 py-1 rounded-md border ${
            isOverLimit
              ? 'bg-rose-50 text-rose-700 border-rose-200 font-bold'
              : 'bg-slate-100 text-slate-600 border-slate-200'
          }`}
        >
          {charCount.toLocaleString()} / {MAX_CHARS.toLocaleString()}
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="relative">
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Paste the job offer, SMS, WhatsApp message, or email here... (e.g., 'Congratulations! Your application has been approved. Pay ₹1,499 registration fee immediately...')"
            rows={7}
            disabled={isLoading}
            className="w-full bg-white text-slate-900 placeholder-slate-400 rounded-xl p-4 text-sm sm:text-base focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600 transition-all border border-slate-200 resize-none font-sans leading-relaxed disabled:opacity-60 disabled:bg-slate-50"
          />
        </div>

        {error && (
          <div className="flex items-center gap-2.5 text-rose-800 bg-rose-50 border border-rose-200 px-4 py-3 rounded-xl text-sm font-medium">
            <ShieldAlert className="w-4 h-4 flex-shrink-0 text-rose-600" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex items-center justify-between gap-4 pt-1">
          <button
            type="button"
            onClick={onClear}
            disabled={isLoading || !message}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-all disabled:opacity-30 disabled:cursor-not-allowed border border-slate-200"
          >
            <RotateCcw className="w-4 h-4" />
            Clear Input
          </button>

          <button
            type="submit"
            disabled={isLoading || !message.trim()}
            className="flex-1 max-w-xs inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl font-semibold text-white bg-blue-600 hover:bg-blue-700 active:bg-blue-800 transition-all shadow-sm disabled:opacity-50 disabled:cursor-not-allowed text-sm sm:text-base"
          >
            {isLoading ? (
              <>
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                <span>
                  {/https?:\/\//i.test(message)
                    ? 'Checking linked source...'
                    : 'Analyzing message...'}
                </span>
              </>
            ) : (
              <>
                <span>Analyze Message</span>
                <Send className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
