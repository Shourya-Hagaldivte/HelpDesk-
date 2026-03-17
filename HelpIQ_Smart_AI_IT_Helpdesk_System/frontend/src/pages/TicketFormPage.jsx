import { useMemo, useState } from 'react'
import { api } from '../api/client'
import SectionCard from '../components/SectionCard'
import { CategoryBadge, PriorityBadge, StatusBadge } from '../components/Badges'

const initialForm = {
  employee_id: '',
  issue_description: '',
}

export default function TicketFormPage() {
  const [form, setForm] = useState(initialForm)
  const [employeePreview, setEmployeePreview] = useState(null)
  const [ticket, setTicket] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [loadingEmployee, setLoadingEmployee] = useState(false)
  const [error, setError] = useState('')

  const canSubmit = useMemo(() => {
    return form.employee_id.trim() && form.issue_description.trim().length >= 10
  }, [form])

  const lookupEmployee = async (employeeId) => {
    if (!employeeId) {
      setEmployeePreview(null)
      return
    }

    setLoadingEmployee(true)
    try {
      const response = await api.get(`/employees/${employeeId}`)
      setEmployeePreview(response.data)
    } catch (lookupError) {
      setEmployeePreview(null)
    } finally {
      setLoadingEmployee(false)
    }
  }

  const handleChange = (event) => {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))

    if (name === 'employee_id') {
      const trimmed = value.trim()
      if (trimmed.length >= 8) {
        lookupEmployee(trimmed)
      } else {
        setEmployeePreview(null)
      }
    }
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      const response = await api.post('/ticket', form)
      setTicket(response.data)
      setForm(initialForm)
      setEmployeePreview(null)
    } catch (submitError) {
      setError(submitError?.response?.data?.detail || 'Failed to create ticket.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
      <SectionCard
        title="Employee Ticket Submission"
        subtitle="Demo the full happy path: submit an issue, let AI classify it, and watch the dashboard update live."
      >
        <form className="space-y-5" onSubmit={handleSubmit}>
          <div className="grid gap-5 md:grid-cols-2">
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-slate-700">Employee ID</span>
              <input
                type="text"
                name="employee_id"
                value={form.employee_id}
                onChange={handleChange}
                placeholder="EMP-10004"
                className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 outline-none transition focus:border-slate-900"
              />
            </label>

            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div className="text-sm font-semibold text-slate-700">Employee context preview</div>
              {loadingEmployee ? (
                <p className="mt-3 text-sm text-slate-500">Looking up employee...</p>
              ) : employeePreview ? (
                <div className="mt-3 space-y-2 text-sm text-slate-600">
                  <p><strong>Department:</strong> {employeePreview.department}</p>
                  <p><strong>Location:</strong> {employeePreview.location}</p>
                  <p><strong>Job level:</strong> {employeePreview.job_level}</p>
                  <p><strong>Primary OS:</strong> {employeePreview.primary_device_os}</p>
                </div>
              ) : (
                <p className="mt-3 text-sm text-slate-500">Enter a valid employee ID from the mock dataset.</p>
              )}
            </div>
          </div>

          <label className="block">
            <span className="mb-2 block text-sm font-semibold text-slate-700">Issue description</span>
            <textarea
              name="issue_description"
              value={form.issue_description}
              onChange={handleChange}
              rows="8"
              placeholder="Example: VPN is not working, urgent, I have a client meeting in 30 minutes and cannot access internal dashboards."
              className="w-full rounded-2xl border border-slate-300 bg-white px-4 py-3 outline-none transition focus:border-slate-900"
            />
          </label>

          {error ? (
            <div className="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
              {error}
            </div>
          ) : null}

          <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-slate-900 px-5 py-4 text-white">
            <div>
              <div className="text-sm font-semibold">Winning demo flow</div>
              <div className="mt-1 text-sm text-slate-300">
                Submit Ticket → AI Classification → Smart Routing → Live Dashboard Update
              </div>
            </div>
            <button
              type="submit"
              disabled={!canSubmit || submitting}
              className="rounded-full bg-white px-5 py-3 text-sm font-bold text-slate-900 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? 'Submitting...' : 'Create AI Ticket'}
            </button>
          </div>
        </form>
      </SectionCard>

      <SectionCard
        title="Latest AI Output"
        subtitle="Judges will love seeing the system explain what it understood and where it routed the request."
      >
        {ticket ? (
          <div className="space-y-5">
            <div className="flex flex-wrap gap-2">
              <CategoryBadge value={ticket.category} />
              <PriorityBadge value={ticket.priority} />
              <StatusBadge value={ticket.status} />
            </div>

            <div className="rounded-2xl bg-slate-50 p-4">
              <div className="text-xs uppercase tracking-wide text-slate-500">Ticket ID</div>
              <div className="mt-2 text-2xl font-bold text-slate-900">{ticket.ticket_id}</div>
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <InfoBox label="Assigned Team" value={ticket.assigned_team} />
              <InfoBox label="SLA Target" value={`${ticket.sla_target_hours} hrs`} />
              <InfoBox label="Subcategory" value={ticket.subcategory} />
              <InfoBox label="Model / Engine" value={ticket.classification_source || 'heuristic'} />
            </div>

            <div>
              <div className="text-sm font-semibold text-slate-700">AI summary</div>
              <p className="mt-2 rounded-2xl bg-slate-50 p-4 text-sm leading-6 text-slate-700">{ticket.ai_summary}</p>
            </div>

            <div>
              <div className="text-sm font-semibold text-slate-700">Suggested next steps</div>
              <ol className="mt-3 space-y-2">
                {ticket.suggested_resolution_steps?.map((step, index) => (
                  <li key={index} className="rounded-2xl bg-sky-50 px-4 py-3 text-sm text-slate-700">
                    <span className="mr-2 font-bold text-sky-700">{index + 1}.</span>
                    {step}
                  </li>
                ))}
              </ol>
            </div>
          </div>
        ) : (
          <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-6 text-sm text-slate-500">
            No live ticket yet. Submit one from the form to preview AI classification, routing, and resolution guidance.
          </div>
        )}
      </SectionCard>
    </div>
  )
}

function InfoBox({ label, value }) {
  return (
    <div className="rounded-2xl bg-slate-50 p-4">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-2 text-sm font-semibold text-slate-900">{value}</div>
    </div>
  )
}
