import React from "react";
import Link from "next/link";
import { LucideIcon, ArrowRight, Clock, Award, ShieldCheck } from "lucide-react";

interface Props {
  title: string;
  subtitle: string;
  description: string;
  icon: LucideIcon;
  href: string;
  duration: string;
  badge: string;
  modelConnected?: boolean;
}

export const ExperimentCard: React.FC<Props> = ({
  title,
  subtitle,
  description,
  icon: Icon,
  href,
  duration,
  badge,
  modelConnected = false,
}) => {
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm flex flex-col justify-between hover:border-slate-300 hover:shadow-md transition-all group">
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="w-12 h-12 rounded-xl bg-slate-900 flex items-center justify-center text-white shadow-sm group-hover:scale-105 transition-transform">
            <Icon className="w-6 h-6 text-accent-400" />
          </div>
          <div className="flex flex-col items-end gap-1">
            <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
              {badge}
            </span>
            {modelConnected && (
              <span className="text-[10px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2 py-0.5 rounded-full flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-pulse" />
                GRU Predictor Active
              </span>
            )}
          </div>
        </div>

        <div>
          <div className="text-xs font-semibold text-slate-600 uppercase tracking-wider">{subtitle}</div>
          <h3 className="text-lg font-bold text-slate-900 group-hover:text-indigo-950 transition-colors">
            {title}
          </h3>
          <p className="text-xs text-slate-600 mt-2 leading-relaxed">
            {description}
          </p>
        </div>
      </div>

      <div className="pt-6 mt-4 border-t border-slate-100 flex items-center justify-between">
        <div className="flex items-center gap-1 text-xs text-slate-600 font-medium">
          <Clock className="w-3.5 h-3.5" />
          <span>{duration}</span>
        </div>
        <Link
          href={href}
          className="inline-flex items-center gap-1 text-xs font-semibold px-3 py-1.5 rounded-lg bg-slate-900 text-white hover:bg-slate-800 transition-colors"
        >
          <span>Start Experiment</span>
          <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
        </Link>
      </div>
    </div>
  );
};
