import { NavLink } from 'react-router-dom'

const links = [
  { label: 'Submit Ticket', to: '/' },
  { label: 'Agent Dashboard', to: '/dashboard' },
  { label: 'Analytics', to: '/analytics' },
]

export default function NavBar() {
  return (
    <header className="sticky top-0 z-20 border-b border-slate-200/80 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <div>
          <div className="text-xs font-semibold uppercase tracking-[0.25em] text-sky-600">HelpIQ</div>
          <div className="text-lg font-bold text-slate-900">Smart AI IT Helpdesk System</div>
        </div>

        <nav className="flex flex-wrap items-center gap-2">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                `rounded-full px-4 py-2 text-sm font-medium transition ${
                  isActive
                    ? 'bg-slate-900 text-white shadow-soft'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`
              }
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  )
}
