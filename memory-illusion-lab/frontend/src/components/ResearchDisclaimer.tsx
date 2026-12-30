import React from "react";
import { AlertCircle, ShieldAlert } from "lucide-react";

interface Props {
  variant?: "standard" | "compact" | "banner";
  className?: string;
}

export const ResearchDisclaimer: React.FC<Props> = ({ variant = "standard", className = "" }) => {
  if (variant === "compact") {
    return (
      <div className={`flex items-center gap-2 text-xs text-slate-500 py-1 ${className}`}>
        <AlertCircle className="w-3.5 h-3.5 text-slate-400 shrink-0" />
        <span>Research & educational platform. Not a psychological assessment or clinical diagnosis.</span>
      </div>
    );
  }

  if (variant === "banner") {
    return (
      <div className={`bg-amber-50/70 border-b border-amber-200/60 px-4 py-2 text-xs text-amber-800 flex items-center justify-center gap-2 ${className}`}>
        <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0" />
        <span>
          <strong>Academic Research Notice:</strong> Memory Illusion Lab is designed for cognitive psychology education. Experimental predictions are computational estimates, not psychological evaluations.
        </span>
      </div>
    );
  }

  return (
    <div className={`bg-slate-50 border border-slate-200 rounded-xl p-4 text-xs text-slate-600 flex items-start gap-3 ${className}`}>
      <div className="p-1.5 bg-slate-200/60 rounded-lg shrink-0 mt-0.5">
        <AlertCircle className="w-4 h-4 text-slate-700" />
      </div>
      <div className="space-y-1">
        <h4 className="font-semibold text-slate-900 text-xs">Scientific & Educational Disclaimer</h4>
        <p className="leading-relaxed">
          This platform is an academic research demonstration developed for cognitive psychology inquiry. Memory distortions, false recalls, and deep learning predictions represent experimental statistical patterns derived from research data (OSF DRM Study, Mak 2024), not individual psychological health or cognitive capacity.
        </p>
      </div>
    </div>
  );
};
