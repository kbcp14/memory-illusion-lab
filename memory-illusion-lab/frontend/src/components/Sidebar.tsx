import React from "react";
import Link from "next/link";
import { useRouter } from "next/router";
import {
  LayoutDashboard,
  BrainCircuit,
  Eye,
  Clock,
  Sparkles,
  Database,
  BookOpen,
  ArrowRight,
  FlaskConical,
  Lightbulb,
} from "lucide-react";

export const Sidebar: React.FC = () => {
  const router = useRouter();

  const experimentItems = [
    { label: "False Memory Test", href: "/experiments/word-association", icon: BrainCircuit, badge: "DRM" },
    { label: "Visual Memory Test", href: "/experiments/visual-memory", icon: Eye, badge: "Images" },
    { label: "Memory Over Time", href: "/experiments/memory-delay", icon: Clock, badge: "Retention" },
  ];

  const mainItems = [
    { label: "Lab Dashboard", href: "/dashboard", icon: LayoutDashboard },
    { label: "Memory Insights", href: "/insights", icon: Lightbulb },
    { label: "Research Hub", href: "/research", icon: Database },
    { label: "About Research", href: "/about", icon: BookOpen },
  ];

  return (
    <aside className="w-64 shrink-0 bg-white border-r border-slate-200 hidden lg:flex flex-col justify-between py-6 min-h-[calc(100vh-4rem)]">
      <div className="space-y-6 px-4">
        {/* Main Nav */}
        <div>
          <h3 className="px-3 text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">
            Main
          </h3>
          <nav className="space-y-1">
            {mainItems.map((item) => {
              const Icon = item.icon;
              const isActive = router.pathname === item.href;
              return (
                <Link
                  key={item.label}
                  href={item.href}
                  className={`flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-slate-900 text-white font-semibold shadow-sm"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
                  }`}
                >
                  <Icon className={`w-4 h-4 ${isActive ? "text-accent-400" : "text-slate-400"}`} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Interactive Experiments */}
        <div>
          <h3 className="px-3 text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">
            Interactive Experiments
          </h3>
          <nav className="space-y-1">
            {experimentItems.map((item) => {
              const Icon = item.icon;
              const isActive = router.pathname === item.href;
              return (
                <Link
                  key={item.label}
                  href={item.href}
                  className={`flex items-center justify-between px-3 py-2 rounded-xl text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-slate-900 text-white font-semibold shadow-sm"
                      : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className={`w-4 h-4 ${isActive ? "text-accent-400" : "text-slate-400"}`} />
                    <span className="text-xs">{item.label}</span>
                  </div>
                  <span
                    className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${
                      isActive
                        ? "bg-white/20 text-white"
                        : "bg-slate-100 text-slate-500"
                    }`}
                  >
                    {item.badge}
                  </span>
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Psychology highlight */}
        <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-2xl space-y-1.5">
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-800">
            <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
            <span>Interactive Psychology</span>
          </div>
          <p className="text-[11px] text-slate-500 leading-relaxed">
            Experience cognitive memory illusions firsthand, then discover why your brain reconstructs information this way.
          </p>
        </div>
      </div>

      {/* Footer link to technical research */}
      <div className="px-4">
        <Link
          href="/research"
          className="block p-3 bg-indigo-50/60 hover:bg-indigo-50 border border-indigo-100 rounded-2xl text-xs space-y-1 transition-colors"
        >
          <div className="font-semibold text-indigo-950 flex items-center justify-between">
            <span>Research & ML Hub</span>
            <ArrowRight className="w-3.5 h-3.5 text-indigo-600" />
          </div>
          <p className="text-[11px] text-indigo-700/80 leading-tight">
            View full 488-participant dataset statistics, model metrics, and feature importances.
          </p>
        </Link>
      </div>
    </aside>
  );
};
