import React, { useEffect } from "react";
import { useRouter } from "next/router";
import Link from "next/link";
import { Layout } from "../components/Layout";
import { ArrowRight, Cpu } from "lucide-react";

export default function ModelsRedirectPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/research");
  }, [router]);

  return (
    <Layout showSidebar={true} title="Redirecting to Research Hub...">
      <div className="bg-white border border-slate-200 rounded-3xl p-8 text-center space-y-4 max-w-lg mx-auto mt-12 shadow-sm">
        <div className="w-12 h-12 rounded-2xl bg-teal-50 text-accent-700 flex items-center justify-center mx-auto">
          <Cpu className="w-6 h-6" />
        </div>
        <h2 className="text-xl font-bold text-slate-900">Moving to Research Hub</h2>
        <p className="text-xs text-slate-600">
          Model benchmarks, ROC-AUC comparisons, and feature importance analyses have been consolidated into our unified Research Hub.
        </p>
        <div>
          <Link
            href="/research"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition-colors"
          >
            <span>Go to Research Hub</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>
    </Layout>
  );
}
