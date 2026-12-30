import React from "react";
import Link from "next/link";
import { useRouter } from "next/router";
import { Brain, Sparkles, BookOpen, Layers, LineChart, FlaskConical } from "lucide-react";

export const Navbar: React.FC = () => {
  const router = useRouter();

  const navLinks = [
    { label: "Home", href: "/" },
    { label: "Lab Dashboard", href: "/dashboard" },
    { label: "Lab Insights", href: "/insights" },
    { label: "Research Hub", href: "/research" },
    { label: "About", href: "/about" },
  ];

  return (
        <header className="sticky top-0 z-50 bg-transparent backdrop-blur-md border-b border-slate-200 transition-colors duration-300 ease-in-out">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-xl bg-slate-900 flex items-center justify-center text-white shadow-sm transition-transform group-hover:scale-105">
            <Brain className="w-5 h-5 text-accent-400" />
          </div>
          <div>
            <div className="font-semibold text-slate-900 tracking-tight leading-none flex items-center gap-1.5">
              Memory Illusion Lab
              <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-accent-50 text-accent-700 border border-accent-200">
                Cognitive Lab
              </span>
            </div>
            <div className="text-[11px] text-slate-500 tracking-tight mt-0.5">
              Interactive Cognitive Psychology Platform
            </div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1">
          {navLinks.map((link) => {
            const isActive =
              router.pathname === link.href ||
              (link.href !== "/" && router.pathname.startsWith(link.href));
            return (
              <Link
                key={link.label}
                href={link.href}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? "text-slate-900 bg-slate-100 font-semibold"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            href="/experiments/word-association"
            className="inline-flex items-center gap-1.5 text-xs font-semibold px-3.5 py-2 rounded-xl bg-slate-900 text-white hover:bg-slate-800 transition-colors shadow-sm"
          >
            <FlaskConical className="w-3.5 h-3.5 text-accent-400" />
            <span>Try False Memory Test</span>
          </Link>
        </div>
      </div>
    </header>
  );
};
