import { useEffect, useState } from 'react'
import { Plus, X } from 'lucide-react'
import SkillTag from '../components/SkillTag'

const API_BASE_URL = 'http://172.21.221.90:8000'
const TOKEN_KEY = 'skillswap_token'

function SkillEditor({ title, kind, skills, setSkills }) {
  const [input, setInput] = useState('')

  const add = () => {
    if (!input.trim()) return

    setSkills([
      ...skills,
      {
        label: input.trim(),
        level: 'Beginner',
      },
    ])

    setInput('')
  }

  return (
    <div className="rounded-lg border-2 border-plum bg-white p-4">
      <p className="font-display font-bold text-plum mb-3">
        {title}
      </p>

      <div className="flex flex-wrap gap-2 mb-3 min-h-8">
        {skills.map((s, i) => (
          <span
            key={`${s.label}-${i}`}
            className="inline-flex items-center gap-1"
          >
            <SkillTag
              label={s.label}
              level={s.level}
              kind={kind}
            />

            <button
              onClick={() =>
                setSkills(
                  skills.filter((_, idx) => idx !== i)
                )
              }
              className="text-plum/30 hover:text-coral"
            >
              <X size={13} />
            </button>
          </span>
        ))}

        {skills.length === 0 && (
          <p className="text-plum/40 text-xs font-mono">
            No skills added yet.
          </p>
        )}
      </div>

      <div className="flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && add()}
          placeholder={
            kind === 'teach'
              ? 'e.g. Photoshop'
              : 'e.g. German'
          }
          className="flex-1 rounded-md border border-plum/20 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
        />

        <button
          onClick={add}
          className="rounded-md bg-plum text-paper px-3 flex items-center justify-center hover:opacity-90"
        >
          <Plus size={16} />
        </button>
      </div>
    </div>
  )
}

export default function Profile() {
  const [teaches, setTeaches] = useState([])
  const [learns, setLearns] = useState([])

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  // LOAD PROFILE
  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const token = localStorage.getItem(TOKEN_KEY)

        if (!token) {
          throw new Error('Please login again')
        }

        const response = await fetch(
          `${API_BASE_URL}/profile/me`,
          {
            headers: {
              Accept: 'application/json',
              Authorization: `Bearer ${token}`,
            },
          }
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            data.error || data.detail || 'Failed to load profile'
          )
        }

        setTeaches(
          (data.skills_to_teach || []).map((skill) => ({
            label: skill.name,
            level: skill.proficiency,
          }))
        )

        setLearns(
          (data.skills_to_learn || []).map((skill) => ({
            label: skill.name,
            level: skill.proficiency,
          }))
        )
      } catch (err) {
        console.error('Profile error:', err)
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    fetchProfile()
  }, [])

  // SAVE PROFILE
  const saveProfile = async () => {
    try {
      setSaving(true)
      setMessage('')
      setError('')

      const token = localStorage.getItem(TOKEN_KEY)

      if (!token) {
        throw new Error('Please login again')
      }

      const response = await fetch(
        `${API_BASE_URL}/profile/me`,
        {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            skills_to_teach: teaches.map((skill) => ({
              name: skill.label,
              proficiency: skill.level,
            })),

            skills_to_learn: learns.map((skill) => ({
              name: skill.label,
              proficiency: skill.level,
            })),
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || 'Failed to save profile'
        )
      }

      setMessage('Profile saved successfully! 🎉')
    } catch (err) {
      console.error('Save profile error:', err)
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="text-center py-12">
        Loading profile...
      </div>
    )
  }

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-1">
          Your profile
        </p>

        <h1 className="font-display text-2xl font-bold text-plum">
          Build your trade card
        </h1>

        <p className="text-plum/50 text-sm mt-1">
          This is what other students see when they discover you.
        </p>
      </div>

      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 text-red-600 p-3 text-sm">
          {error}
        </div>
      )}

      {message && (
        <div className="rounded-md bg-green-50 border border-green-200 text-green-600 p-3 text-sm">
          {message}
        </div>
      )}

      <div className="grid sm:grid-cols-2 gap-4">
        <SkillEditor
          title="I can teach"
          kind="teach"
          skills={teaches}
          setSkills={setTeaches}
        />

        <SkillEditor
          title="I want to learn"
          kind="learn"
          skills={learns}
          setSkills={setLearns}
        />
      </div>

      <button
        onClick={saveProfile}
        disabled={saving}
        className="rounded-lg bg-marigold text-plum font-display font-bold px-5 py-2.5 shadow-[3px_3px_0_0_var(--color-plum)] hover:-translate-y-0.5 transition-transform disabled:opacity-50"
      >
        {saving ? 'Saving...' : 'Save profile'}
      </button>
    </div>
  )
}