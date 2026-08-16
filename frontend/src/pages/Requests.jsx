import { useEffect, useState } from 'react'
import { Check, X, Clock } from 'lucide-react'

const API_BASE_URL = 'http://172.21.221.90:8000'
const TOKEN_KEY = 'skillswap_token'

export default function Requests() {
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionId, setActionId] = useState(null)

  // GET PENDING REQUESTS
  const fetchRequests = async () => {
    try {
      setLoading(true)
      setError('')

      const token = localStorage.getItem(TOKEN_KEY)

      if (!token) {
        throw new Error('Please login again')
      }

      const response = await fetch(
        `${API_BASE_URL}/sessions?status=pending`,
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
          data.error || data.detail || 'Failed to load requests'
        )
      }

      setRequests(data)
    } catch (err) {
      console.error('Requests error:', err)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRequests()
  }, [])

  // ACCEPT / REJECT
  const respondToRequest = async (sessionId, status) => {
    try {
      setActionId(sessionId)
      setError('')

      const token = localStorage.getItem(TOKEN_KEY)

      if (!token) {
        throw new Error('Please login again')
      }

      const response = await fetch(
        `${API_BASE_URL}/sessions/${sessionId}`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            status,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.error || data.detail || 'Failed to update request'
        )
      }

      // Remove accepted/rejected request from pending list
      setRequests((current) =>
        current.filter((request) => request.id !== sessionId)
      )
    } catch (err) {
      console.error('Request action error:', err)
      setError(err.message)
    } finally {
      setActionId(null)
    }
  }

  if (loading) {
    return (
      <div className="text-center py-12 text-plum/60">
        Loading requests...
      </div>
    )
  }

  return (
    <div className="max-w-2xl space-y-5">
      {/* HEADER */}
      <div>
        <p className="font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-1">
          Skill swap
        </p>

        <h1 className="font-display text-2xl font-bold text-plum">
          Requests
        </h1>

        <p className="text-plum/50 text-sm mt-1">
          Students who want to swap skills with you.
        </p>
      </div>

      {/* ERROR */}
      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 text-red-600 p-3 text-sm">
          {error}
        </div>
      )}

      {/* NO REQUESTS */}
      {requests.length === 0 ? (
        <div className="rounded-lg border-2 border-plum bg-white p-8 text-center">
          <Clock
            size={28}
            className="mx-auto mb-3 text-plum/30"
          />

          <h2 className="font-display font-bold text-plum">
            No pending requests
          </h2>

          <p className="text-sm text-plum/50 mt-1">
            You're all caught up!
          </p>
        </div>
      ) : (
        /* REQUEST LIST */
        <div className="space-y-3">
          {requests.map((request) => (
            <div
              key={request.id}
              className="rounded-lg border-2 border-plum bg-white p-5"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="font-display font-bold text-lg text-plum">
                    {request.requester_name}
                  </p>

                  <p className="text-sm text-plum/50 mt-1">
                    wants to swap <strong>{request.skill_name}</strong>
                  </p>
                </div>

                <span className="text-xs font-mono bg-marigold/20 text-plum px-2 py-1 rounded">
                  Pending
                </span>
              </div>

              {/* SESSION DETAILS */}
              <div className="mt-4 rounded-md bg-plum/5 p-3 text-sm">
                <p className="text-plum">
                  <strong>Day:</strong> {request.day}
                </p>

                <p className="text-plum mt-1">
                  <strong>Time:</strong>{' '}
                  {request.start_time} - {request.end_time}
                </p>

                {request.message && (
                  <p className="text-plum/60 mt-2">
                    "{request.message}"
                  </p>
                )}
              </div>

              {/* ACTION BUTTONS */}
              <div className="flex gap-2 mt-4">
                <button
                  onClick={() =>
                    respondToRequest(request.id, 'accepted')
                  }
                  disabled={actionId === request.id}
                  className="flex-1 rounded-md bg-plum text-paper px-4 py-2.5 font-display font-bold text-sm hover:opacity-90 disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  <Check size={16} />

                  {actionId === request.id
                    ? 'Updating...'
                    : 'Accept'}
                </button>

                <button
                  onClick={() =>
                    respondToRequest(request.id, 'rejected')
                  }
                  disabled={actionId === request.id}
                  className="flex-1 rounded-md border-2 border-coral text-coral px-4 py-2.5 font-display font-bold text-sm hover:bg-coral/5 disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  <X size={16} />
                  Decline
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}