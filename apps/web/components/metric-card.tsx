type MetricCardProps = {
  label: string;
  value: string;
  hint: string;
};

export function MetricCard({ label, value, hint }: MetricCardProps) {
  return (
    <div className="glass shadow-panel rounded-3xl p-5 transition-transform duration-300 hover:-translate-y-1">
      <div className="text-xs uppercase tracking-[0.35em] text-amber-200/75">{label}</div>
      <div className="mt-3 text-3xl font-semibold text-white">{value}</div>
      <div className="mt-2 text-sm leading-6 text-slate-300">{hint}</div>
    </div>
  );
}
