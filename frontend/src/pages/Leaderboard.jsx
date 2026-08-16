import { useEffect, useState } from 'react'
import { Trophy, Star, Award } from 'lucide-react'

const API_BASE_URL = 'http://172.21.221.90:8000'
const TOKEN_KEY = 'skillswap_token'
const USER_KEY = 'skillswap_user'

const RANK_COLOR = {
  1: 'text-marigold-deep',
  2: 'text-plum/50',
  3: 'text-coral',
}

export default function Leaderboard() {
  const [leaderboard, setLeaderboard] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [currentUserId, setCurrentUserId] = useState(null)

  useEffect(() => {
    try {
      const savedUser = JSON.parse(
        localStorage.getItem(USER_KEY) || 'null'
      )

      if (savedUser?.id) {
        setCurrentUserId(savedUser.id)
      }
    } catch {
      setCurrentUserId(null)
    }
  }, [])

  useEffect(() => {
    const fetchLeaderboard = async () => {
      try {
        setLoading(true)
        setError('')

        const token = localStorage.getItem(TOKEN_KEY)

        if (!token) {
          throw new Error('Please login again')
        }

        const response = await fetch(
          `${API_BASE_URL}/leaderboard?limit=50`,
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
            data.error ||
            data.detail ||
            'Failed to load leaderboard'
          )
        }

        setLeaderboard(Array.isArray(data) ? data : [])
      } catch (err) {
        console.error('Leaderboard error:', err)
        setError(
          err.message || 'Failed to load leaderboard'
        )
      } finally {
        setLoading(false)
      }
    }

    fetchLeaderboard()
  }, [])

  if (loading) {
    return (
      <div className="max-w-2xl">
        <div className="text-center py-12 text-plum/60 font-mono text-sm">
          Loading leaderboard...
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-2xl space-y-5">
      {/* HEADER */}
      <div>
        <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-1">
          Campus rankings
        </p>

        <h1 className="font-display text-2xl font-bold text-plum flex items-center gap-2">
          <Trophy
            size={22}
            className="text-marigold-deep"
          />

          Leaderboard
        </h1>

        <p className="text-plum/50 text-sm mt-1">
          Students ranked by skill-swap points and achievements.
        </p>
      </div>

      {/* ERROR */}
      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 text-red-600 p-3 text-sm">
          {error}
        </div>
      )}

      {/* EMPTY STATE */}
      {!error && leaderboard.length === 0 && (
        <div className="rounded-lg border-2 border-plum bg-white p-8 text-center">
          <Trophy
            size={30}
            className="mx-auto mb-3 text-plum/25"
          />

          <h2 className="font-display font-bold text-plum">
            No rankings yet
          </h2>

          <p className="text-sm text-plum/50 mt-1">
            Complete skill-swap sessions to start earning points.
          </p>
        </div>
      )}

      {/* LEADERBOARD */}
      {leaderboard.length > 0 && (
        <div className="rounded-lg border-2 border-plum bg-white overflow-hidden">
          {leaderboard.map((student, index) => {
            const isCurrentUser =
              currentUserId &&
              Number(student.student_id) === Number(currentUserId)

            const rank =
              student.rank || index + 1

            return (
              <div
                key={student.student_id}
                className={`animate-slide-right flex items-center gap-4 px-4 py-4 transition-all hover:translate-x-1 hover:bg-tradeblue/5 ${index !== leaderboard.length - 1
                  ? 'border-b border-plum/10'
                  : ''
                  } ${isCurrentUser
                    ? 'bg-marigold/10'
                    : ''
                  }`}
                style={{
                  animationDelay: `${index * 70}ms`,
                }}
              >
                {/* RANK */}
                <div className="w-8 shrink-0 text-center">
                  <span
                    className={`font-display font-bold text-lg ${RANK_COLOR[rank] ||
                      'text-plum/30'
                      }`}
                  >
                    {rank}
                  </span>
                </div>

                {/* AVATAR */}
                {student.avatar_url ? (
                  <img
                    src={student.avatar_url}
                    alt={student.full_name}
                    className="w-10 h-10 rounded-full object-cover border border-plum/10 shrink-0"
                  />
                ) : (
                  <div className="w-10 h-10 rounded-full bg-plum text-paper flex items-center justify-center font-display font-bold shrink-0">
                    {student.full_name
                      ?.charAt(0)
                      ?.toUpperCase() || '?'}
                  </div>
                )}

                {/* STUDENT INFO */}
                <div className="flex-1 min-w-0">
                  <p className="font-display font-semibold text-sm text-plum truncate">
                    {student.full_name}

                    {isCurrentUser && (
                      <span className="ml-2 font-mono text-[10px] uppercase tracking-wide text-marigold-deep">
                        You
                      </span>
                    )}
                  </p>

                  <div className="flex flex-wrap items-center gap-2 mt-1">
                    {student.college_or_dept && (
                      <span className="font-mono text-[10px] text-plum/40 truncate">
                        {student.college_or_dept}
                      </span>
                    )}

                    <span className="font-mono text-[10px] text-plum/40">
                      {student.total_sessions_completed || 0}{' '}
                      sessions
                    </span>

                    <span className="flex items-center gap-1 font-mono text-[10px] text-marigold-deep">
                      <Star size={10} fill="currentColor" />

                      {Number(
                        student.average_rating || 0
                      ).toFixed(1)}
                    </span>
                  </div>
                </div>

                {/* BADGES + POINTS */}
                <div className="flex flex-col items-end gap-1 shrink-0">
                  <div className="flex items-center gap-1">
                    {Array.isArray(student.badges) &&
                      student.badges
                        .slice(0, 3)
                        .map((badge, badgeIndex) => {
                          const badgeName =
                            typeof badge === 'string'
                              ? badge
                              : badge?.name ||
                              badge?.label ||
                              'Badge'

                          return (
                            <span
                              key={`${student.student_id}-${badgeIndex}`}
                              title={badgeName}
                              className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-marigold/15 text-marigold-deep"
                            >
                              {badgeIndex === 0 ? (
                                <Award size={14} />
                              ) : (
                                <Trophy size={13} />
                              )}
                            </span>
                          )
                        })}
                  </div>

                  <span className="font-mono text-sm font-bold text-plum">
                    {student.points || 0} pts
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* FOOTER INFO */}
      {leaderboard.length > 0 && (
        <p className="text-center font-mono text-[10px] uppercase tracking-wide text-plum/30">
          Rankings are based on accumulated skill-swap points
        </p>
      )}
    </div>
  )
}
