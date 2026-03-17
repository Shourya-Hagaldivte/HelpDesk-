export function PriorityBadge({ value }) {
  const styles = {
    High: 'bg-rose-100 text-rose-700',
    Medium: 'bg-amber-100 text-amber-700',
    Low: 'bg-emerald-100 text-emerald-700',
  }

  return <span className={`rounded-full px-3 py-1 text-xs font-semibold ${styles[value] || 'bg-slate-100 text-slate-700'}`}>{value}</span>
}

export function StatusBadge({ value }) {
  const styles = {
    Open: 'bg-sky-100 text-sky-700',
    'In Progress': 'bg-violet-100 text-violet-700',
    Resolved: 'bg-emerald-100 text-emerald-700',
  }

  return <span className={`rounded-full px-3 py-1 text-xs font-semibold ${styles[value] || 'bg-slate-100 text-slate-700'}`}>{value}</span>
}

export function CategoryBadge({ value }) {
  return <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">{value}</span>
}
