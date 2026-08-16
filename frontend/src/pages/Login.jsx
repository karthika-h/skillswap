import { useState } from 'react'
import { ArrowRightLeft } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Login() {
  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const { login, signup } = useAuth()
  const navigate = useNavigate()

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (mode === 'login') {
        await login({ email: form.email, password: form.password })
      } else {
        await signup({ name: form.name, email: form.email, password: form.password })
      }
      navigate('/')
    } catch (err) {
      setError('Something went wrong — check your details and try again.')
    }
  }

  return (
    <div className="min-h-screen paper-grain flex items-center justify-center px-4">
      <div className="w-full max-w-sm animate-slide-down">
        <div className="flex items-center justify-center gap-2 font-display font-bold text-xl text-plum mb-8">
          <span className="w-8 h-8 rounded-md bg-plum text-marigold flex items-center justify-center">
            <ArrowRightLeft size={16} />
          </span>
          SkillSwap
        </div>

        <div className="rounded-lg border-2 border-plum bg-white shadow-[4px_4px_0_0_var(--color-plum)] p-6">
          <div className="flex mb-6 rounded-md bg-plum/5 p-1">
            <button
              onClick={() => setMode('login')}
              className={`flex-1 py-2 rounded font-mono text-xs uppercase tracking-wide transition-colors ${
                mode === 'login' ? 'bg-plum text-paper' : 'text-plum/50'
              }`}
            >
              Log in
            </button>
            <button
              onClick={() => setMode('signup')}
              className={`flex-1 py-2 rounded font-mono text-xs uppercase tracking-wide transition-colors ${
                mode === 'signup' ? 'bg-plum text-paper' : 'text-plum/50'
              }`}
            >
              Create account
            </button>
          </div>

          <h1 className="font-display text-lg font-bold text-plum mb-1">
            {mode === 'login' ? 'Welcome back' : 'Join the trade'}
          </h1>
          <p className="text-plum/50 text-xs mb-5">
            {mode === 'login' ? 'Log in to see your matches.' : 'Set up your account to start swapping skills.'}
          </p>

          <form onSubmit={submit} className="space-y-3">
            {error && (
              <p className="text-coral text-xs font-mono bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
                {error}
              </p>
            )}
            {mode === 'signup' && (
              <div>
                <label className="font-mono text-[10px] uppercase tracking-wide text-plum/50">Name</label>
                <input
                  required
                  value={form.name}
                  onChange={update('name')}
                  placeholder="Your name"
                  className="w-full mt-1 rounded-md border border-plum/20 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
                />
              </div>
            )}
            <div>
              <label className="font-mono text-[10px] uppercase tracking-wide text-plum/50">College email</label>
              <input
                required
                type="email"
                value={form.email}
                onChange={update('email')}
                placeholder="you@college.edu"
                className="w-full mt-1 rounded-md border border-plum/20 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
              />
            </div>
            <div>
              <label className="font-mono text-[10px] uppercase tracking-wide text-plum/50">Password</label>
              <input
                required
                type="password"
                value={form.password}
                onChange={update('password')}
                placeholder="••••••••"
                className="w-full mt-1 rounded-md border border-plum/20 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
              />
            </div>

            <button
              type="submit"
              className="w-full rounded-lg bg-marigold text-plum font-display font-bold py-2.5 mt-2 shadow-[3px_3px_0_0_var(--color-plum)] hover:-translate-y-0.5 transition-transform"
            >
              {mode === 'login' ? 'Log in' : 'Create account'}
            </button>
          </form>
        </div>

        <p className="text-center text-plum/40 text-xs font-mono mt-4">
          {mode === 'login' ? "New here? " : 'Already have an account? '}
          <button onClick={() => setMode(mode === 'login' ? 'signup' : 'login')} className="text-tradeblue font-semibold hover:underline">
            {mode === 'login' ? 'Create an account' : 'Log in'}
          </button>
        </p>
      </div>
    </div>
  )
}
