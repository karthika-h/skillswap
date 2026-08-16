import { useEffect, useState } from 'react'
import { Search, Sparkles } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import StudentCard from '../components/StudentCard'

const API_BASE_URL = 'http://172.21.221.90:8000'

export default function Matches() {
  const [query, setQuery] = useState('')
  const [students, setStudents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const navigate = useNavigate()

  useEffect(() => {
    const fetchMatches = async () => {
      try {
        const saved = localStorage.getItem('skillswap_user')
        const user = saved ? JSON.parse(saved) : null

        const response = await fetch(`${API_BASE_URL}/matches`, {
          headers: {
            Accept: 'application/json',
            Authorization: `Bearer ${user?.token}`,
          },
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.error || data.detail || 'Failed to load matches')
        }

        setStudents(data)
      } catch (err) {
        console.error('Error fetching matches:', err)
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    fetchMatches()
  }, [])

  const filtered = students.filter((s) => {
    const q = query.toLowerCase()

    if (!q) return true

    return (
      s.full_name?.toLowerCase().includes(q) ||
      s.shared_skills?.some((skill) =>
        skill.toLowerCase().includes(q)
      ) ||
      s.skills_they_teach_you_want?.some((skill) =>
        skill.name.toLowerCase().includes(q)
      ) ||
      s.skills_you_teach_they_want?.some((skill) =>
        skill.name.toLowerCase().includes(q)
      )
    )
  })

  if (loading) {
    return (
      <div className="text-center py-12">
        Loading matches...
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12 text-red-500">
        Failed to load matches: {error}
      </div>
    )
  }

  return (
    <div className="space-y-8">

      {/* HERO */}
      <section className="rounded-xl bg-plum text-paper p-6 sm:p-8 relative overflow-hidden animate-slide-down">
        <Sparkles
          size={100}
          className="absolute -right-4 -top-4 text-marigold/15"
        />

        <p className="font-mono text-[11px] uppercase tracking-widest text-marigold mb-2">
          Smart Match
        </p>

        <h1 className="font-display text-2xl sm:text-3xl font-bold leading-tight max-w-md">
          Trade what you know for what you want to learn.
        </h1>

        <p className="text-paper/60 text-sm mt-2 max-w-sm">
          Ranked by mutual fit — skill overlap, proficiency gap, and availability.
        </p>
      </section>

      {/* SEARCH */}
      <div
        className="relative animate-slide-down"
        style={{ animationDelay: '80ms' }}
      >
        <Search
          size={16}
          className="absolute left-3.5 top-1/2 -translate-y-1/2 text-plum/40"
        />

        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search a skill or a name…"
          className="w-full rounded-lg border-2 border-plum bg-white pl-10 pr-4 py-2.5 text-sm font-body placeholder:text-plum/40 focus:outline-none focus:ring-2 focus:ring-tradeblue"
        />
      </div>

      {/* MATCH CARDS */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((s, i) => (
          <StudentCard
            key={s.student_id}
            student={{
              id: s.student_id,
              name: s.full_name,
              avatar: s.avatar_url,
              department: s.college_or_dept,
              matchScore: s.match_score,

              teaches:
                s.skills_they_teach_you_want?.map((skill) => ({
                  label: skill.name,
                  level: skill.proficiency,
                })) || [],

              learns:
                s.skills_you_teach_they_want?.map((skill) => ({
                  label: skill.name,
                  level: skill.proficiency,
                })) || [],

              rating: s.teacher_rating,
              ratingsCount: s.total_ratings_count,
            }}
            index={i}

            // VIEW PROFILE
            onViewProfile={() => {
              navigate(`/profile/${s.student_id}`)
            }}
          />
        ))}

        {filtered.length === 0 && (
          <p className="col-span-full text-center text-plum/50 font-mono text-sm py-12">
            No matches for "{query}" — try another skill.
          </p>
        )}
      </div>
    </div>
  )
}