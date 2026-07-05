import type { ReactNode } from "react";

type PanelProps = {
  title: string;
  eyebrow: string;
  children: ReactNode;
};

export function Panel({ title, eyebrow, children }: PanelProps) {
  return (
    <section className="glass shadow-panel rounded-[2rem] border border-white/10 p-6">
      <div className="mb-5">
        <div className="text-xs uppercase tracking-[0.35em] text-teal-300/80">{eyebrow}</div>
        <h2 className="mt-3 text-2xl font-semibold tracking-tight text-white">{title}</h2>
      </div>
      {children}
    </section>
  );
}
