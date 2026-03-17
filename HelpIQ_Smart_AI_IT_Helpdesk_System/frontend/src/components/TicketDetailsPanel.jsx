import { CategoryBadge, PriorityBadge, StatusBadge } from './Badges'

const statuses = ['Open', 'In Progress', 'Resolved']

export default function TicketDetailsPanel({ ticket, onStatusChange, updating }) {
  if (!ticket) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-6 text-sm text-slate-500">
        Select a ticket to view AI triage details, routing notes, and suggested resolutions.
      </div>
    )
  }

  return (
    <div className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
      <div className="flex flex-wrap items-center gap-2">
        <CategoryBadge value={ticket.category} />
        <PriorityBadge value={ticket.priority} />
        <StatusBadge value={ticket.status} />
      </div>

      <div>
        <div className="text-sm font-semibold uppercase tracking-wide text-slate-500">Ticket</div>
        <h3 className="mt-2 text-2xl font-bold text-slate-900">{ticket.ticket_id}</h3>
        <p className="mt-2 text-sm text-slate-600">{ticket.ai_summary}</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Detail label="Employee" value={`${ticket.employee_id} • ${ticket.employee.department}`} />
        <Detail label="Location" value={ticket.employee.location} />
        <Detail label="Job level" value={ticket.employee.job_level} />
        <Detail label="Device OS" value={ticket.employee.primary_device_os} />
        <Detail label="Assigned team" value={ticket.assigned_team} />
        <Detail label="SLA target" value={`${ticket.sla_target_hours ?? '-'} hrs`} />
      </div>

      <div>
        <div className="text-sm font-semibold text-slate-700">Original issue</div>
        <p className="mt-2 rounded-2xl bg-slate-50 p-4 text-sm leading-6 text-slate-700">{ticket.issue_description}</p>
      </div>

      <div>
        <div className="text-sm font-semibold text-slate-700">Suggested resolution steps</div>
        <ol className="mt-3 space-y-2">
          {(ticket.suggested_resolution_steps || []).map((step, index) => (
            <li key={`${ticket.ticket_id}-${index}`} className="rounded-2xl bg-slate-50 px-4 py-3 text-sm text-slate-700">
              <span className="mr-3 inline-flex h-6 w-6 items-center justify-center rounded-full bg-slate-900 text-xs font-bold text-white">
                {index + 1}
              </span>
              {step}
            </li>
          ))}
        </ol>
      </div>

      <div>
        <div className="text-sm font-semibold text-slate-700">Routing notes</div>
        <ul className="mt-3 space-y-2 text-sm text-slate-600">
          {(ticket.routing_notes || []).map((note, index) => (
            <li key={`${ticket.ticket_id}-note-${index}`} className="rounded-xl bg-sky-50 px-4 py-3">
              {note}
            </li>
          ))}
        </ul>
      </div>

      <div className="border-t border-slate-100 pt-4">
        <div className="mb-3 text-sm font-semibold text-slate-700">Update status</div>
        <div className="flex flex-wrap gap-2">
          {statuses.map((status) => (
            <button
              key={status}
              disabled={updating}
              onClick={() => onStatusChange?.(status)}
              className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                ticket.status === status
                  ? 'bg-slate-900 text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              } disabled:cursor-not-allowed disabled:opacity-60`}
            >
              {updating && ticket.status !== status ? 'Updating...' : status}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

function Detail({ label, value }) {
  return (
    <div className="rounded-2xl bg-slate-50 p-4">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-2 text-sm font-semibold text-slate-900">{value}</div>
    </div>
  )
}
