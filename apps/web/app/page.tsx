"use client";

import { useMemo, useState, useTransition } from "react";
import { Activity, ArrowUpRight, BrainCircuit, ShieldAlert, Sigma, Workflow } from "lucide-react";
import { analyzeRepository, type AnalysisReport } from "@/lib/api";
import { MetricCard } from "@/components/metric-card";
import { Panel } from "@/components/panel";

export default function HomePage() {
  const [repositoryPath, setRepositoryPath] = useState("");
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  const topRecommendations = useMemo(() => report?.recommendations.slice(0, 3) ?? [], [report]);

  const runAnalysis = () => {
    setError(null);
    startTransition(async () => {
      try {
        const result = await analyzeRepository(repositoryPath.trim());
        setReport(result);
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : "Analysis failed");
      }
    });
  };

  return (
    <main className="min-h-screen text-slate-50">
      <div className="grid-overlay fixed inset-0 opacity-35" />
      <div className="relative mx-auto flex min-h-screen w-full max-w-[1600px] flex-col gap-10 px-6 py-8 md:px-10 lg:px-12">
        <header className="glass shadow-panel rounded-[2rem] border border-white/10 p-6 md:p-8">
          <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-3xl">
              <div className="inline-flex items-center gap-2 rounded-full border border-amber-300/20 bg-amber-300/10 px-4 py-2 text-xs uppercase tracking-[0.35em] text-amber-100">
                <Workflow className="h-3.5 w-3.5" />
                Autonomous Software Engineering Platform
              </div>
              <h1 className="display-title mt-6 text-5xl font-semibold tracking-tight text-white md:text-7xl">
                EvolveOS turns repositories into an evolving engineering system.
              </h1>
              <p className="mt-5 max-w-2xl text-base leading-8 text-slate-300 md:text-lg">
                Analyze architecture, surface risk, forecast technical debt, and turn low-risk improvements into explainable engineering actions.
              </p>
            </div>

            <div className="grid gap-3 rounded-[1.75rem] border border-white/10 bg-white/5 p-4 text-sm text-slate-200">
              <div className="flex items-center gap-3">
                <BrainCircuit className="h-4 w-4 text-amber-200" />
                Code digital twin generation
              </div>
              <div className="flex items-center gap-3">
                <Sigma className="h-4 w-4 text-teal-300" />
                Technical debt forecasting
              </div>
              <div className="flex items-center gap-3">
                <ShieldAlert className="h-4 w-4 text-rose-300" />
                Security and drift detection
              </div>
              <div className="flex items-center gap-3">
                <Activity className="h-4 w-4 text-emerald-300" />
                Scenario simulation and recovery planning
              </div>
            </div>
          </div>
        </header>

        <section className="grid gap-4 lg:grid-cols-[1.4fr_0.6fr]">
          <div className="glass shadow-panel rounded-[2rem] border border-white/10 p-5 md:p-6">
            <label className="text-xs uppercase tracking-[0.35em] text-slate-300">Repository path</label>
            <div className="mt-3 flex flex-col gap-3 md:flex-row">
              <input
                className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-4 text-sm text-white outline-none transition focus:border-amber-300/60"
                placeholder="C:\\Users\\you\\projects\\my-repo"
                value={repositoryPath}
                onChange={(event) => setRepositoryPath(event.target.value)}
              />
              <button
                type="button"
                onClick={runAnalysis}
                disabled={isPending || repositoryPath.trim().length === 0}
                className="inline-flex items-center justify-center gap-2 rounded-2xl bg-amber-300 px-5 py-4 text-sm font-semibold text-slate-950 transition hover:bg-amber-200 disabled:cursor-not-allowed disabled:bg-slate-600 disabled:text-slate-300"
              >
                {isPending ? "Analyzing..." : "Run analysis"}
                <ArrowUpRight className="h-4 w-4" />
              </button>
            </div>
            {error ? <p className="mt-4 text-sm text-rose-300">{error}</p> : null}
          </div>

          <div className="glass shadow-panel rounded-[2rem] border border-white/10 p-5 md:p-6">
            <div className="text-xs uppercase tracking-[0.35em] text-teal-300">Output contract</div>
            <p className="mt-4 text-sm leading-7 text-slate-300">
              Every recommendation includes explanation, confidence, expected impact, effort, risks, and a rollback strategy.
            </p>
          </div>
        </section>

        {report ? (
          <div className="grid gap-6 xl:grid-cols-3">
            <div className="grid gap-6 xl:col-span-2">
              <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
                <MetricCard label="Files" value={report.metrics.file_count.toString()} hint="Repository surface scanned by the digital twin." />
                <MetricCard label="Average complexity" value={report.metrics.average_complexity.toFixed(2)} hint="Weighted branching complexity across the repository." />
                <MetricCard label="Security findings" value={report.metrics.security_findings.toString()} hint="Unsafe execution or secret-like patterns detected." />
                <MetricCard label="Documentation" value={`${Math.round(report.metrics.documentation_coverage * 100)}%`} hint="Documentation coverage inferred from the current source tree." />
              </div>

              <Panel title="Evolution DNA" eyebrow="Repository profile">
                <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
                  {Object.entries(report.evolution_dna).map(([key, value]) => (
                    <div key={key} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="text-xs uppercase tracking-[0.3em] text-slate-400">{key}</div>
                      <div className="mt-3 text-3xl font-semibold text-white">{value.toFixed(1)}</div>
                    </div>
                  ))}
                </div>
              </Panel>

              <Panel title="Recommendations" eyebrow="Explainable engineering actions">
                <div className="grid gap-4">
                  {topRecommendations.map((recommendation) => (
                    <article key={recommendation.title} className="rounded-2xl border border-white/10 bg-slate-950/60 p-5">
                      <div className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
                        <h3 className="text-lg font-semibold text-white">{recommendation.title}</h3>
                        <span className="text-xs uppercase tracking-[0.35em] text-amber-200">Confidence {Math.round(recommendation.confidence * 100)}%</span>
                      </div>
                      <p className="mt-4 text-sm leading-7 text-slate-300">{recommendation.explanation}</p>
                      <div className="mt-4 grid gap-3 text-sm text-slate-200 md:grid-cols-2">
                        <div><span className="text-slate-400">Impact:</span> {recommendation.expected_impact}</div>
                        <div><span className="text-slate-400">Effort:</span> {recommendation.estimated_effort}</div>
                        <div className="md:col-span-2"><span className="text-slate-400">Rollback:</span> {recommendation.rollback_strategy}</div>
                      </div>
                    </article>
                  ))}
                </div>
              </Panel>
            </div>

            <div className="grid gap-6">
              <Panel title="Architecture debate" eyebrow="AI engineering council">
                <div className="space-y-4">
                  {report.architecture_debate.perspectives.map((perspective) => (
                    <div key={perspective.role} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <div className="font-semibold text-white">{perspective.role}</div>
                        <div className="text-xs uppercase tracking-[0.3em] text-teal-300">{Math.round(perspective.confidence * 100)}%</div>
                      </div>
                      <p className="mt-3 text-sm leading-6 text-slate-300">{perspective.stance}</p>
                      <p className="mt-3 text-xs leading-6 text-slate-400">{perspective.rationale}</p>
                    </div>
                  ))}
                  <div className="rounded-2xl border border-amber-300/20 bg-amber-300/10 p-4 text-sm leading-7 text-amber-50">
                    {report.architecture_debate.balanced_decision}
                  </div>
                </div>
              </Panel>

              <Panel title="Project survival" eyebrow="Scenario simulation">
                <div className="space-y-4 text-sm text-slate-200">
                  {report.scenarios.map((scenario) => (
                    <div key={scenario.name} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <div className="font-semibold text-white">{scenario.name}</div>
                        <div className="text-xs uppercase tracking-[0.3em] text-amber-200">{Math.round(scenario.resilience_score)} resilience</div>
                      </div>
                      <p className="mt-3 leading-6 text-slate-300">{scenario.description}</p>
                    </div>
                  ))}
                </div>
              </Panel>

              <Panel title="Timeline" eyebrow="Evolution time machine">
                <div className="space-y-3">
                  {report.evolution_timeline.map((event) => (
                    <div key={`${event.commit}-${event.generation}`} className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300">
                      <div className="flex items-center justify-between gap-3 text-white">
                        <span>{event.message}</span>
                        <span className="text-xs uppercase tracking-[0.3em] text-slate-400">Gen {event.generation}</span>
                      </div>
                      <p className="mt-2 break-all text-xs text-slate-400">{event.timestamp}</p>
                    </div>
                  ))}
                </div>
              </Panel>
            </div>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <MetricCard label="Digital twin" value="Live" hint="Graph-based repository understanding." />
            <MetricCard label="Forecasting" value="Ready" hint="Technical debt and risk projection pipeline." />
            <MetricCard label="Debate mode" value="Online" hint="Multi-agent engineering decision support." />
            <MetricCard label="Automation" value="Prepared" hint="Low-risk recommendation and PR workflow foundation." />
          </div>
        )}
      </div>
    </main>
  );
}
