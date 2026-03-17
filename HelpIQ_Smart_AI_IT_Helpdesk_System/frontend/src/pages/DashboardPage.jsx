import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api/client'
import SectionCard from '../components/SectionCard'
import TicketTable from '../components/TicketTable'
import TicketDetailsPanel from '../components/TicketDetailsPanel'
import StatCard from '../components/StatCard'
import { useTicketSocket } from '../hooks/useTicketSocket'

export default function DashboardPage() {
  const [tickets, setTickets] = useState([])
  const [selectedTicket, setSelectedTicket] = useState(null)
  const [loading, setLoading] = useState(true)
  const [updatingStatus, setUpdatingStatus] = useState(false)
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    category: '',
    search: '',
  })

  const loadTickets = useCallback(async () => {
    const params = {}
    Object.entries(filters).forEach(([key, value]) => {
      if (value) {
        params[key] = value
      }
    })

    const response = await api.get('/tickets', { params })
    setTickets(response.data)

    if (response.data.length > 0) {
      setSelectedTicket((current) => {
        if (!current) return response.data[0]
        return response.data.find((ticket) => ticket.ticket_id === current.ticket_id) || response.data[0]
      })
    } else {
      setSelectedTicket(null)
    }
  }, [filters])

  useEffect(() => {
    let active = true

    const run = async () => {
      setLoading(true)
      try {
        if (active) {
          await loadTickets()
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
  }, [loadTickets])

  useTicketSocket(
    useCallback(
      (payload) => {
        if (payload?.event === 'ticket_created' || payload?.event === 'ticket_updated') {
          loadTickets()
        }
      },
      [loadTickets]
    )
  )

  const loadTicketDetails = async (ticketId) => {
    const response = await api.get(`/tickets/${ticketId}`)
    setSelectedTicket(response.data)
  }

  const handleSelectTicket = async (ticket) => {
    setSelectedTicket(ticket)
    await loadTicketDetails(ticket.ticket_id)
  }

  const handleStatusChange = async (status) => {
    if (!selectedTicket || selectedTicket.status === status) {
      return
    }

    setUpdatingStatus(true)
    try {
      const response = await api.put(`/ticket/${selectedTicket.ticket_id}`, { status })
      setSelectedTicket(response.data)
      await loadTickets()
    } finally {
      setUpdatingStatus(false)
    }
  }

  const stats = useMemo(() => {
    const openCount = tickets.filter((ticket) => ticket.status === 'Open').length
    const inProgressCount = tickets.filter((ticket) => ticket.status === 'In Progress').length
    const highPriority = tickets.filter((ticket) => ticket.priority === 'High').length

    return {
      total: tickets.length,
      openCount,
      inProgressCount,
      highPriority,
    }
  }, [tickets])

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-4">
        <StatCard title="Tickets in view" value={stats.total} subtitle="Current filtered queue" />
        <StatCard title="Open" value={stats.openCount} subtitle="Waiting for action" />
        <StatCard title="In Progress" value={stats.inProgressCount} subtitle="Actively being handled" />
        <StatCard title="High Priority" value={stats.highPriority} subtitle="Needs fast response" />
      </div>

      <SectionCard
        title="Agent Command Center"
        subtitle="Agents can triage faster with AI summaries, routing notes, and one-click status management."
        actions={
          <div className="flex flex-wrap gap-2">
            <FilterSelect label="Status" value={filters.status} onChange={(value) => setFilters((current) => ({ ...current, status: value }))} options={['Open', 'In Progress', 'Resolved']} />
            <FilterSelect label="Priority" value={filters.priority} onChange={(value) => setFilters((current) => ({ ...current, priority: value }))} options={['High', 'Medium', 'Low']} />
            <FilterSelect label="Category" value={filters.category} onChange={(value) => setFilters((current) => ({ ...current, category: value }))} options={['Hardware', 'Software', 'Network', 'Access', 'Security']} />
            <input
              value={filters.search}
              onChange={(event) => setFilters((current) => ({ ...current, search: event.target.value }))}
              placeholder="Search ticket, employee, issue..."
              className="rounded-full border border-slate-300 px-4 py-2 text-sm outline-none focus:border-slate-900"
            />
          </div>
        }
      >
        {loading ? (
          <div className="rounded-2xl bg-slate-50 p-8 text-center text-sm text-slate-500">Loading ticket queue...</div>
        ) : (
          <div className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
            <TicketTable tickets={tickets} selectedTicketId={selectedTicket?.ticket_id} onSelect={handleSelectTicket} />
            <TicketDetailsPanel ticket={selectedTicket} onStatusChange={handleStatusChange} updating={updatingStatus} />
          </div>
        )}
      </SectionCard>
    </div>
  )
}

function FilterSelect({ label, value, onChange, options }) {
  return (
    <label className="flex items-center gap-2 rounded-full border border-slate-200 bg-white px-3 py-2 text-sm text-slate-600">
      <span className="font-medium">{label}</span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="bg-transparent outline-none"
      >
        <option value="">All</option>
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </label>
  )
}
