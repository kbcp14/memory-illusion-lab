import React from "react";
import Link from "next/link";
import {
  Brain,
  BrainCircuit,
  Layers,
  Network,
  Clock,
  Eye,
  ArrowRight,
  BookOpen,
  Sparkles,
  HelpCircle,
  Lightbulb,
  CheckCircle2,
  Share2,
} from "lucide-react";
import { Layout } from "../components/Layout";
import { ResearchDisclaimer } from "../components/ResearchDisclaimer";

interface InsightTopic {
  id: string;
  number: string;
  title: string;
  tagline: string;
  icon: any;
  citation: string;
  keyQuestion: string;
  explanation: string;
  realWorldExample: string;
  experimentLink: string;
  experimentLabel: string;
}

const topics: InsightTopic[] = [
  {
    id: "drm-effect",
    number: "01",
    title: "The Deese–Roediger–McDermott (DRM) Effect",
    tagline: "Why our brains generate memories for words that were never spoken",
    icon: BrainCircuit,
    citation: "Roediger & McDermott (1995); Deese (1959)",
    keyQuestion: "Can several related words make you remember a missing central word?",
    explanation:
      "When people study a list of words that all relate to a single unmentioned theme (such as bed, awake, tired, dream, snooze), over 40% will confidently recall the unpresented theme word ('sleep'). This is not simple guessing: participants frequently report vivid visual or auditory memories of experiencing the word.",
    realWorldExample:
      "Witnessing several details about a car accident (broken glass, screeching tires, dented metal) can lead people to falsely remember seeing a shattered windshield, even if the glass was intact.",
    experimentLink: "/experiments/word-association",
    experimentLabel: "Try False Memory Test",
  },
  {
    id: "reconstructive-memory",
    number: "02",
    title: "Reconstructive Memory: Beyond the Video Camera",
    tagline: "Memory as active reconstruction rather than faithful playback",
    icon: Brain,
    citation: "Sir Frederic Bartlett (1932); Elizabeth Loftus (1975)",
    keyQuestion: "Does your brain record events like a camera, or reconstruct them like a puzzle?",
    explanation:
      "Human memory is not a recording saved to a hard drive. When we recall an event, the brain retrieves fragmented pieces of information and reconstructs the memory using our schemas, expectations, cultural background, and emotional state. In doing so, it fills in gaps with what 'makes sense'.",
    realWorldExample:
      "In Bartlett's classic 'War of the Ghosts' experiment, British participants who read an Indigenous folk story gradually altered cultural details over time, transforming canoes into boats and spirits into illnesses to match their cultural schemas.",
    experimentLink: "/experiments/word-association",
    experimentLabel: "Experience Memory Reconstruction",
  },
  {
    id: "fuzzy-trace-theory",
    number: "03",
    title: "Fuzzy-Trace Theory: Verbatim vs. Gist",
    tagline: "Two parallel memory traces that decay at drastically different rates",
    icon: Layers,
    citation: "Brainerd & Reyna (2002)",
    keyQuestion: "Why do we remember the overall meaning of an event long after the exact words are lost?",
    explanation:
      "Fuzzy-Trace Theory posits that memory encodes two independent parallel traces for every experience: verbatim traces (exact surface words, colors, order) and gist traces (general meaning and emotional significance). Verbatim traces decay rapidly, while gist traces persist. Over time, reliance on gist increases false memories for gist-consistent details.",
    realWorldExample:
      "After reading an article, you can summarize its main thesis weeks later (gist), but you cannot reproduce the exact phrasing or paragraph order (verbatim).",
    experimentLink: "/experiments/memory-delay",
    experimentLabel: "Explore Memory Over Time",
  },
  {
    id: "semantic-networks",
    number: "04",
    title: "Semantic Networks & Spreading Activation",
    tagline: "How thoughts trigger neighboring thoughts across neural associative maps",
    icon: Network,
    citation: "Collins & Loftus (1975); Quillian (1968)",
    keyQuestion: "How does hearing 'fire' automatically prime words like 'red', 'hot', and 'smoke'?",
    explanation:
      "Concepts in the brain are stored as interconnected nodes in a vast semantic web. When a node is activated (e.g., reading 'needle'), electrical and chemical activation automatically spreads outward along associative pathways to connected nodes ('thread', 'pin', 'sharp'). When multiple neighbors are activated simultaneously, their activation converges on the central concept, unconsciously pushing it above the threshold of awareness.",
    realWorldExample:
      "Hearing a brand slogan or seeing a logo can prime associations of hunger, luxury, or trust before conscious reasoning takes place.",
    experimentLink: "/experiments/word-association",
    experimentLabel: "Test Spreading Activation",
  },
  {
    id: "perceptual-familiarity",
    number: "05",
    title: "Perceptual Familiarity & Signal Detection",
    tagline: "The tension between knowing an item feels familiar and remembering where you saw it",
    icon: Eye,
    citation: "Yonelinas (2002); Green & Swets (1966)",
    keyQuestion: "Why can someone's face feel intensely familiar even when you cannot remember who they are?",
    explanation:
      "Dual-process models of recognition memory distinguish recollection (retrieval of specific episodic context, such as where and when you met someone) from familiarity (a fast, graded feeling of prior exposure). When a visual lure shares perceptual or categorical traits with studied items, the brain generates a strong familiarity signal that can be mistaken for true recollection.",
    realWorldExample:
      "Seeing a bystander's face at a robbery scene can lead to false recognition during a police lineup because their face feels familiar, an error known as unconscious transference.",
    experimentLink: "/experiments/visual-memory",
    experimentLabel: "Try Visual Recognition Test",
  },
  {
    id: "forgetting-curve",
    number: "06",
    title: "The Forgetting Curve & Rehearsal Suppression",
    tagline: "The limits of working memory and the mathematics of forgetting",
    icon: Clock,
    citation: "Hermann Ebbinghaus (1885); Baddeley (1986)",
    keyQuestion: "How fast do we forget new information without rehearsal?",
    explanation:
      "Working memory maintains verbal representations in the phonological loop for only 2 to 3 seconds unless renewed by active subvocal rehearsal. When distraction prevents rehearsal, verbatim recall collapses along Ebbinghaus's logarithmic curve: the steepest drop occurs in the first minutes, after which the rate of forgetting slows.",
    realWorldExample:
      "Trying to remember a phone number or verification code while someone asks you an unrelated question immediately clears the digits from your phonological loop.",
    experimentLink: "/experiments/memory-delay",
    experimentLabel: "Test Rehearsal Suppression",
  },
];

export default function InsightsPage() {
  return (
    <Layout showSidebar={true} title="Memory Lab Insights — Cognitive Psychology Guide">
      <div className="space-y-10 max-w-5xl mx-auto">
        {/* Header */}
        <div className="pb-6 border-b border-slate-200">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-accent-700">
            <BookOpen className="w-4 h-4" />
            <span>Educational Knowledge Base</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight mt-1">
            Memory Lab Insights
          </h1>
          <p className="text-slate-600 text-sm mt-2 max-w-3xl leading-relaxed">
            Explore the foundational theories, landmark experiments, and cognitive mechanisms that explain why
            human memory is not a passive recording device, but an active, reconstructive system.
          </p>
        </div>

        {/* Quick Nav Pill Row */}
        <div className="flex flex-wrap gap-2">
          {topics.map((t) => (
            <a
              key={t.id}
              href={`#${t.id}`}
              className="px-3.5 py-1.5 rounded-xl bg-white border border-slate-200 hover:border-slate-400 text-xs font-semibold text-slate-700 transition-colors shadow-xs"
            >
              {t.number}. {t.title.split(":")[0]}
            </a>
          ))}
        </div>

        {/* Topics List */}
        <div className="space-y-8">
          {topics.map((topic) => {
            const IconComponent = topic.icon;
            return (
              <div
                key={topic.id}
                id={topic.id}
                className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-sm space-y-6 scroll-mt-24 transition-all hover:border-slate-300"
              >
                {/* Topic Header */}
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-4 border-b border-slate-100">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="w-7 h-7 rounded-lg bg-teal-50 text-accent-700 font-extrabold text-xs flex items-center justify-center">
                        {topic.number}
                      </span>
                      <span className="text-xs font-bold uppercase tracking-wider text-slate-600">
                        {topic.citation}
                      </span>
                    </div>
                    <h2 className="text-2xl font-bold text-slate-900 mt-1">{topic.title}</h2>
                    <p className="text-xs text-slate-600 font-medium">{topic.tagline}</p>
                  </div>

                  <Link
                    href={topic.experimentLink}
                    className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-semibold text-xs transition-colors shrink-0 self-start"
                  >
                    <span>{topic.experimentLabel}</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>

                {/* Question & Explanation Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Left: Scientific Explanation */}
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-xs font-bold text-accent-700">
                      <Lightbulb className="w-4 h-4" />
                      <span>{topic.keyQuestion}</span>
                    </div>
                    <p className="text-xs text-slate-600 leading-relaxed">{topic.explanation}</p>
                  </div>

                  {/* Right: Real-World Example */}
                  <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/80 space-y-2">
                    <div className="flex items-center gap-1.5 text-xs font-bold text-slate-900">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                      <span>Real-World Scenario</span>
                    </div>
                    <p className="text-xs text-slate-600 leading-relaxed italic">
                      "{topic.realWorldExample}"
                    </p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom CTA to Hub */}
        <div className="bg-slate-900 text-white rounded-3xl p-8 shadow-sm flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
          <div className="space-y-2 max-w-xl">
            <h3 className="text-xl font-bold">Ready to Dive Into the Research Data?</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Explore the empirical benchmarks, ROC-AUC comparisons, and feature importance analyses
              derived from 488 participants in our Open Science Framework research dataset.
            </p>
          </div>
          <Link
            href="/research"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-accent-700 text-white font-semibold text-xs hover:bg-accent-800 transition-colors shrink-0 shadow-sm"
          >
            <span>Open Research Hub</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <ResearchDisclaimer />
      </div>
    </Layout>
  );
}
