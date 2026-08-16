import { NavLink, Outlet, useNavigate, useLocation } from 'react-router-dom'
import { ArrowRightLeft, Flame, Coins, LogOut } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const NAV = [
  { to: '/', label: 'Matches' },
  { to: '/profile', label: 'Profile' },
  { to: '/requests', label: 'Requests' },
  { to: '/sessions', label: 'Sessions' },
  { to: '/leaderboard', label: 'Leaderboard' },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen paper-grain">
      <header className="border-b-2 border-plum bg-paper sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2 font-display font-bold text-lg text-plum">
            <span className="w-7 h-7 rounded-md bg-plum text-marigold flex items-center justify-center">
              <ArrowRightLeft size={15} className="animate-spin-slow" />
            </span>
            SkillSwap
          </div>

          <nav className="hidden sm:flex items-center gap-1">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) => {
                  const active =
                    item.to === '/'
                      ? location.pathname === '/' ||
                      location.pathname.startsWith('/profile/')
                      : item.to === '/profile'
                        ? location.pathname === '/profile'
                        : isActive

                  return `font-mono text-xs uppercase tracking-wide px-3 py-2 rounded-md transition-colors ${active
                      ? 'bg-plum text-paper'
                      : 'text-plum/60 hover:text-plum hover:bg-plum/5'
                    }`
                }}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-3 font-mono text-xs">
            <span className="flex items-center gap-1 text-marigold-deep font-semibold animate-pulse-soft">
              <Coins size={14} /> {user?.points ?? 0}
            </span>
            <span className="flex items-center gap-1 text-coral font-semibold animate-pulse-soft" style={{ animationDelay: '0.4s' }}>
              <Flame size={14} /> {user?.streak ?? 0}
            </span>
            <span className="hidden sm:inline text-plum/40">|</span>
            <span className="hidden sm:inline text-plum/70 font-semibold">{user?.name}</span>
            <button onClick={handleLogout} className="text-plum/40 hover:text-coral" title="Log out">
              <LogOut size={14} />
            </button>
          </div>
        </div>

        <nav className="sm:hidden flex overflow-x-auto gap-1 px-4 pb-2">
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `font-mono text-[11px] uppercase tracking-wide px-3 py-1.5 rounded-md whitespace-nowrap ${isActive ? 'bg-plum text-paper' : 'text-plum/60'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-8 animate-fade-in">
        <Outlet />
      </main>
    </div>
  )
}
