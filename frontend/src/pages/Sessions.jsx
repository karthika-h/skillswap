import { useEffect, useState } from 'react'
import { Star, X, CheckCircle } from 'lucide-react'
import SessionCard from '../components/SessionCard'
import { useAuth } from '../context/AuthContext'

const API_BASE_URL = 'http://172.21.221.90:8000'
const TOKEN_KEY = 'skillswap_token'

export default function Sessions() {
  const { user } = useAuth()

  const [sessions, setSessions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [completingId, setCompletingId] = useState(null)

  const [ratingSession, setRatingSession] = useState(null)
  const [score, setScore] = useState(5)
  const [comment, setComment] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [ratingMessage, setRatingMessage] = useState('')

  const [ratedSessionIds, setRatedSessionIds] = useState(() => {
    try {
      return JSON.parse(
        localStorage.getItem('skillswap_rated_sessions') || '[]'
      )
    } catch {
      return []
    }
  })

  // =========================
  // LOAD SESSIONS
  // =========================
  useEffect(() => {
    const fetchSessions = async () => {
      try {
        setLoading(true)
        setError('')

        const token = localStorage.getItem(TOKEN_KEY)

        if (!token) {
          throw new Error('Please login again')
        }

        const response = await fetch(`${API_BASE_URL}/sessions`, {
          headers: {
            Accept: 'application/json',
            Authorization: `Bearer ${token}`,
          },
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            data.error || data.detail || 'Failed to load sessions'
          )
        }

        setSessions(data)
      } catch (err) {
        console.error('Sessions error:', err)
        setError(err.message || 'Failed to load sessions')
      } finally {
        setLoading(false)
      }
    }

    fetchSessions()
  }, [])

  // =========================
  // COMPLETE SESSION
  // =========================
  const completeSession = async (sessionId) => {
    try {
      setCompletingId(sessionId)
      setError('')

      const token = localStorage.getItem(TOKEN_KEY)

      if (!token) {
        throw new Error('Please login again')
      }

      const response = await fetch(
        `${API_BASE_URL}/sessions/${sessionId}/complete`,
        {
          method: 'PATCH',
          headers: {
            Accept: 'application/json',
            Authorization: `Bearer ${token}`,
          },
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || 'Failed to complete session'
        )
      }

      // Replace the old session with the completed session
      setSessions((current) =>
        current.map((session) =>
          session.id === sessionId ? data : session
        )
      )
    } catch (err) {
      console.error('Complete session error:', err)
      setError(err.message || 'Failed to complete session')
    } finally {
      setCompletingId(null)
    }
  }

  // =========================
  // SUBMIT RATING
  // =========================
  const submitRating = async () => {
    if (!ratingSession) {
      return
    }

    try {
      setSubmitting(true)
      setRatingMessage('')

      const token = localStorage.getItem(TOKEN_KEY)

      if (!token) {
        throw new Error('Please login again')
      }

      const response = await fetch(`${API_BASE_URL}/ratings`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          session_id: ratingSession.id,
          score: score,
          comment: comment.trim(),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || 'Failed to submit rating'
        )
      }

      setRatingMessage('Rating submitted successfully! ⭐')

      const updatedRatedIds = [
        ...new Set([...ratedSessionIds, ratingSession.id]),
      ]

      setRatedSessionIds(updatedRatedIds)

      localStorage.setItem(
        'skillswap_rated_sessions',
        JSON.stringify(updatedRatedIds)
      )

      setTimeout(() => {
        setRatingSession(null)
        setScore(5)
        setComment('')
        setRatingMessage('')
      }, 1200)
    } catch (err) {
      console.error('Rating error:', err)

      const message = err.message || 'Failed to submit rating'

      if (
        ratingSession &&
        message.toLowerCase().includes('already submitted')
      ) {
        const updatedRatedIds = [
          ...new Set([...ratedSessionIds, ratingSession.id]),
        ]

        setRatedSessionIds(updatedRatedIds)

        localStorage.setItem(
          'skillswap_rated_sessions',
          JSON.stringify(updatedRatedIds)
        )
      }

      setRatingMessage(message)
    } finally {
      setSubmitting(false)
    }
  }

  // =========================
  // LOADING
  // =========================
  if (loading) {
    return (
      <div className="text-center py-12 text-plum">
        Loading sessions...
      </div>
    )
  }

  // =========================
  // ERROR
  // =========================
  if (error && sessions.length === 0) {
    return (
      <div className="text-center py-12 text-red-500">
        Failed to load sessions: {error}
      </div>
    )
  }

  // =========================
  // FILTER SESSIONS
  // =========================
  const upcoming = sessions.filter(
    (session) =>
      session.status === 'accepted' ||
      session.status === 'pending'
  )

  const completed = sessions.filter(
    (session) => session.status === 'completed'
  )

  // =========================
  // GET OTHER PERSON
  // =========================
  const getOtherPersonName = (session) => {
    if (user?.id === session.requester_id) {
      return session.receiver_name
    }

    return session.requester_name
  }

  // =========================
  // PAGE
  // =========================
  return (
    <>
      <div className="max-w-2xl space-y-8">

        {/* =========================
            HEADER
            ========================= */}
        <div>
          <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-1">
            Your calendar
          </p>

          <h1 className="font-display text-2xl font-bold text-plum">
            Sessions
          </h1>

          <p className="text-plum/50 text-sm mt-1">
            Manage your upcoming and completed skill-swap sessions.
          </p>
        </div>

        {/* =========================
            ERROR MESSAGE
            ========================= */}
        {error && (
          <div className="rounded-md bg-red-50 border border-red-200 text-red-600 p-3 text-sm">
            {error}
          </div>
        )}

        {/* =========================
            UPCOMING
            ========================= */}
        <div className="space-y-3">
          <p className="font-mono text-xs uppercase tracking-wide text-plum/50">
            Upcoming
          </p>

          {upcoming.length === 0 && (
            <p className="text-plum/40 font-mono text-sm py-6 text-center">
              No upcoming sessions.
            </p>
          )}

          {upcoming.map((session) => (
            <div key={session.id} className="space-y-2">

              <SessionCard
                session={{
                  id: session.id,

                  withName: getOtherPersonName(session),

                  skill: session.skill_name,

                  time: `${session.day} · ${session.start_time} - ${session.end_time}`,

                  status: session.status,
                }}
              />

              {/* =========================
                  COMPLETE BUTTON
                  ========================= */}
              {session.status === 'accepted' && (
                <div className="flex justify-end">
                  <button
                    onClick={() => completeSession(session.id)}
                    disabled={completingId === session.id}
                    className="rounded-md bg-plum text-paper px-4 py-2 font-mono text-xs font-semibold hover:opacity-90 disabled:opacity-50 flex items-center gap-2"
                  >
                    <CheckCircle size={15} />

                    {completingId === session.id
                      ? 'Completing...'
                      : 'Mark as completed'}
                  </button>
                </div>
              )}

              {/* =========================
                  PENDING LABEL
                  ========================= */}
              {session.status === 'pending' && (
                <div className="text-right">
                  <span className="font-mono text-[11px] text-marigold-deep">
                    Waiting for response...
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>

        {/* =========================
            COMPLETED
            ========================= */}
        <div className="space-y-3">
          <p className="font-mono text-xs uppercase tracking-wide text-plum/50">
            Completed
          </p>

          {completed.length === 0 && (
            <p className="text-plum/40 font-mono text-sm py-6 text-center">
              No completed sessions yet.
            </p>
          )}

          {completed.map((session) => (
            <div
              key={session.id}
              className="flex items-center justify-between gap-4 rounded-lg border border-plum/15 bg-white px-4 py-3"
            >

              {/* SESSION DETAILS */}
              <div className="min-w-0">
                <p className="font-display font-semibold text-sm text-plum">
                  {session.skill_name}{' '}

                  <span className="font-body font-normal text-plum/50">
                    with{' '}
                    {getOtherPersonName(session)}
                  </span>
                </p>

                <p className="font-mono text-[11px] text-plum/50">
                  {session.day} · {session.start_time} - {session.end_time}
                </p>

                {session.completed_at && (
                  <p className="font-mono text-[10px] text-green-600 mt-1">
                    ✓ Session completed
                  </p>
                )}
              </div>

              {/* RATING BUTTON / RATED STATUS */}
              {ratedSessionIds.includes(session.id) ? (
                <span className="font-mono text-xs font-semibold text-green-600 whitespace-nowrap">
                  ✓ Rated
                </span>
              ) : (
                <button
                  onClick={() => {
                    setRatingSession(session)
                    setScore(5)
                    setComment('')
                    setRatingMessage('')
                  }}
                  className="font-mono text-xs font-semibold text-tradeblue hover:underline whitespace-nowrap"
                >
                  Rate session →
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* =========================
          RATING MODAL
          ========================= */}
      {ratingSession && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-plum/50 p-4">

          <div className="w-full max-w-md rounded-xl border-2 border-plum bg-paper shadow-[6px_6px_0_0_var(--color-plum)]">

            {/* MODAL HEADER */}
            <div className="flex items-center justify-between bg-plum text-paper px-5 py-4 rounded-t-lg">

              <div>
                <p className="font-display font-bold text-lg">
                  Rate your session
                </p>

                <p className="font-mono text-[11px] text-paper/60">
                  {ratingSession.skill_name}
                </p>
              </div>

              <button
                onClick={() => {
                  if (!submitting) {
                    setRatingSession(null)
                    setRatingMessage('')
                  }
                }}
                disabled={submitting}
                className="text-paper/70 hover:text-white disabled:opacity-50"
              >
                <X size={20} />
              </button>
            </div>

            {/* MODAL BODY */}
            <div className="p-5 space-y-5">

              {/* STARS */}
              <div>
                <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-3">
                  Your rating
                </p>

                <div className="flex items-center gap-2">
                  {[1, 2, 3, 4, 5].map((value) => (
                    <button
                      key={value}
                      type="button"
                      onClick={() => setScore(value)}
                      disabled={submitting}
                      className="transition-transform hover:scale-110 disabled:opacity-50"
                    >
                      <Star
                        size={30}
                        fill={
                          value <= score
                            ? 'currentColor'
                            : 'none'
                        }
                        className={
                          value <= score
                            ? 'text-marigold-deep'
                            : 'text-plum/25'
                        }
                      />
                    </button>
                  ))}
                </div>

                <p className="font-mono text-xs text-plum/50 mt-2">
                  {score} out of 5 stars
                </p>
              </div>

              {/* COMMENT */}
              <div>
                <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                  Review
                </p>

                <textarea
                  value={comment}
                  onChange={(event) =>
                    setComment(event.target.value)
                  }
                  placeholder="Tell them how the session went..."
                  rows={4}
                  disabled={submitting}
                  className="w-full rounded-md border-2 border-plum/20 bg-white px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-tradeblue disabled:opacity-60"
                />
              </div>

              {/* MESSAGE */}
              {ratingMessage && (
                <div
                  className={`rounded-md p-3 text-sm ${ratingMessage
                    .toLowerCase()
                    .includes('successfully')
                    ? 'bg-green-50 border border-green-200 text-green-600'
                    : 'bg-red-50 border border-red-200 text-red-600'
                    }`}
                >
                  {ratingMessage}
                </div>
              )}

              {/* BUTTONS */}
              <div className="flex justify-end gap-2">

                <button
                  onClick={() => {
                    if (!submitting) {
                      setRatingSession(null)
                      setRatingMessage('')
                    }
                  }}
                  disabled={submitting}
                  className="rounded-md border border-plum/20 px-4 py-2 text-sm font-mono text-plum hover:bg-plum/5 disabled:opacity-50"
                >
                  Cancel
                </button>

                <button
                  onClick={submitRating}
                  disabled={submitting}
                  className="rounded-md bg-marigold text-plum font-display font-bold px-5 py-2 shadow-[3px_3px_0_0_var(--color-plum)] hover:-translate-y-0.5 transition-transform disabled:opacity-50"
                >
                  {submitting
                    ? 'Submitting...'
                    : 'Submit rating'}
                </button>

              </div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

