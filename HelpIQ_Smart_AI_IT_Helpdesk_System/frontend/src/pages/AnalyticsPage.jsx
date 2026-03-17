import { useCallback, useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Line,
  LineChart,
} from 'recharts'
import { api } from '../api/client'
import SectionCard from '../components/SectionCard'
import StatCard from '../components/StatCard'
import { useTicketSocket } from '../hooks/useTicketSocket'

const chartColors = ['#0f172a', '#0284c7', '#7c3aed', '#16a34a', '#f59e0b', '#ef4444', '#14b8a6', '#8b5cf6']

export default function AnalyticsPage() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)

  const loadAnalytics = useCallback(async () => {
    const response = await api.get('/analytics/summary')
    setSummary(response.data)
  }, [])

  useEffect(() => {
    let active = true

    const run = async () => {
      setLoading(true)
      try {
        if (active) {
          await loadAnalytics()
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    run()
    return () => {
      active = false
    }
  }, [loadAnalytics])

  useTicketSocket(
    useCallback(
      (payload) => {
        if (payload?.event === 'ticket_created' || payload?.event === 'ticket_updated') {
          loadAnalytics()
        }
      },
      [loadAnalytics]
    )
  )

  if (loading || !summary) {
    return <div className="rounded-3xl border border-slate-200 bg-white p-8 text-sm text-slate-500 shadow-soft">Loading analytics...</div>
  }

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3 xl:grid-cols-6">
        <StatCard title="All Tickets" value={summary.totals.all_tickets} subtitle="Historical + live" />
        <StatCard title="Open Queue" value={summary.totals.open_tickets} subtitle="Open + in progress" />
        <StatCard title="Resolved" value={summary.totals.resolved_tickets} subtitle="Closed successfully" />
        <StatCard title="High Priority" value={summary.totals.high_priority_tickets} subtitle="Critical business blockers" />
        <StatCard title="Avg Assignment" value={`${summary.totals.avg_assignment_hours}h`} subtitle="First team touchpoint" />
        <StatCard title="SLA At Risk" value={summary.totals.sla_at_risk} subtitle="Needs intervention" />
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <ChartCard
          title="Tickets by category"
          subtitle="Use this to show where automation creates the most value."
        >
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={summary.by_category}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" name="Tickets" radius={[10, 10, 0, 0]} fill="#0f172a" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Tickets by department"
          subtitle="Great for proving different business functions generate different IT demand."
        >
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={summary.by_department}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" name="Tickets" radius={[10, 10, 0, 0]} fill="#0284c7" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Priority distribution"
          subtitle="Shows whether the queue is dominated by urgent work or routine requests."
        >
          <ResponsiveContainer width="100%" height={320}>
            <PieChart>
              <Pie data={summary.by_priority} dataKey="value" nameKey="name" outerRadius={110}>
                  {summary.by_priority.map((entry, index) => (
                    <Cell key={`priority-${entry.name}`} fill={chartColors[index % chartColors.length]} />
                  ))}
                </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Status mix"
          subtitle="A clean operations view of backlog health and throughput."
        >
          <ResponsiveContainer width="100%" height={320}>
            <PieChart>
              <Pie data={summary.by_status} dataKey="value" nameKey="name" outerRadius={110}>
                  {summary.by_status.map((entry, index) => (
                    <Cell key={`status-${entry.name}`} fill={chartColors[index % chartColors.length]} />
                  ))}
                </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <ChartCard title="Recent ticket trend" subtitle="Useful live demo screen when you submit a fresh ticket.">
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={summary.recent_trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Line type="monotone" dataKey="value" name="Tickets" stroke="#0f172a" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        <SectionCard
          title="Operational insights"
          subtitle="Simple talking points you can say during judging."
        >
          <ul className="space-y-3 text-sm leading-6 text-slate-600">
            <li className="rounded-2xl bg-slate-50 px-4 py-3">
              <strong>Faster triage:</strong> AI classifies tickets instantly instead of waiting for manual reading.
            </li>
            <li className="rounded-2xl bg-slate-50 px-4 py-3">
              <strong>Smarter routing:</strong> location, job level, device OS, and team specialization all shape ticket assignment.
            </li>
            <li className="rounded-2xl bg-slate-50 px-4 py-3">
              <strong>Live visibility:</strong> managers can track category load, priority mix, and SLA risk in real time.
            </li>
            <li className="rounded-2xl bg-slate-50 px-4 py-3">
              <strong>Agent acceleration:</strong> support engineers receive suggested next steps immediately.
            </li>
          </ul>
        </SectionCard>
      </div>
    </div>
  )
}

function ChartCard({ title, subtitle, children }) {
  return (
    <SectionCard title={title} subtitle={subtitle}>
      {children}
    </SectionCard>
  )
}
