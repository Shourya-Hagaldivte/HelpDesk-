import { CategoryBadge, PriorityBadge, StatusBadge } from './Badges'

export default function TicketTable({ tickets, selectedTicketId, onSelect }) {
  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200">
      <div className="max-h-[540px] overflow-auto">
        <table className="min-w-full divide-y divide-slate-200">
          <thead className="sticky top-0 bg-slate-50">
            <tr className="text-left text-xs uppercase tracking-wide text-slate-500">
              <th className="px-4 py-3">Ticket</th>
              <th className="px-4 py-3">Employee</th>
              <th className="px-4 py-3">Issue</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Team</th>
              <th className="px-4 py-3">Priority</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {tickets.map((ticket) => {
              const isSelected = ticket.ticket_id === selectedTicketId
              return (
                <tr
                  key={ticket.ticket_id}
                  className={`cursor-pointer transition hover:bg-slate-50 ${
                    isSelected ? 'bg-sky-50/70' : ''
                  }`}
                  onClick={() => onSelect?.(ticket)}
                >
                  <td className="px-4 py-4 align-top">
                    <div className="font-semibold text-slate-900">{ticket.ticket_id}</div>
                    <div className="mt-1 text-xs text-slate-500">{new Date(ticket.created_at).toLocaleString()}</div>
                  </td>
                  <td className="px-4 py-4 align-top">
                    <div className="font-medium text-slate-900">{ticket.employee_id}</div>
                    <div className="mt-1 text-xs text-slate-500">{ticket.employee.department}</div>
                  </td>
                  <td className="max-w-xs px-4 py-4 align-top text-sm text-slate-700">
                    <div className="font-medium text-slate-900">{ticket.ai_summary}</div>
                    <div className="mt-2 line-clamp-2">{ticket.issue_description}</div>
                  </td>
                  <td className="px-4 py-4 align-top">
                    <CategoryBadge value={ticket.category} />
                  </td>
                  <td className="px-4 py-4 align-top text-sm text-slate-700">{ticket.assigned_team}</td>
                  <td className="px-4 py-4 align-top">
                    <PriorityBadge value={ticket.priority} />
                  </td>
                  <td className="px-4 py-4 align-top">
                    <StatusBadge value={ticket.status} />
                  </td>
                </tr>
              )
            })}
            {tickets.length === 0 ? (
              <tr>
                <td colSpan="7" className="px-4 py-8 text-center text-sm text-slate-500">
                  No tickets found for the selected filters.
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </div>
  )
}
