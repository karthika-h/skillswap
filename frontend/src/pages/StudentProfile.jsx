import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'

const API_BASE_URL = 'http://172.21.221.90:8000'
const TOKEN_KEY = 'skillswap_token'

export default function StudentProfile() {
    const { id } = useParams()
    const navigate = useNavigate()

    const [student, setStudent] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    // Session request states
    const [showRequestForm, setShowRequestForm] = useState(false)
    const [selectedSkill, setSelectedSkill] = useState(null)
    const [day, setDay] = useState('Saturday')
    const [startTime, setStartTime] = useState('18:00')
    const [endTime, setEndTime] = useState('20:00')
    const [message, setMessage] = useState('')
    const [sending, setSending] = useState(false)
    const [requestMessage, setRequestMessage] = useState('')

    useEffect(() => {
        const fetchStudent = async () => {
            try {
                const token = localStorage.getItem(TOKEN_KEY)

                if (!token) {
                    throw new Error('Please login again')
                }

                const response = await fetch(
                    `${API_BASE_URL}/students/${id}`,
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
                        'Failed to load student profile'
                    )
                }

                setStudent(data)
            } catch (err) {
                console.error('Student profile error:', err)
                setError(err.message)
            } finally {
                setLoading(false)
            }
        }

        fetchStudent()
    }, [id])

    // =========================
    // SEND SESSION REQUEST
    // =========================
    const sendSessionRequest = async () => {
        try {
            setSending(true)
            setRequestMessage('')

            const token = localStorage.getItem(TOKEN_KEY)

            if (!token) {
                throw new Error('Please login again')
            }

            if (!selectedSkill) {
                throw new Error('Please select a skill')
            }

            const body = {
                receiver_id: Number(id),
                day,
                start_time: startTime,
                end_time: endTime,
                message: message.trim(),
            }

            // Backend supports skill_id OR skill_name.
            // Prefer skill_id when available.
            if (selectedSkill.id !== undefined && selectedSkill.id !== null) {
                body.skill_id = selectedSkill.id
            } else {
                body.skill_name = selectedSkill.name
            }

            const response = await fetch(
                `${API_BASE_URL}/sessions`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        Accept: 'application/json',
                        Authorization: `Bearer ${token}`,
                    },
                    body: JSON.stringify(body),
                }
            )

            const data = await response.json()

            if (!response.ok) {
                throw new Error(
                    data.error ||
                    data.detail ||
                    'Failed to send session request'
                )
            }

            console.log('Session request created:', data)

            setRequestMessage(
                'Session request sent successfully! 🎉'
            )

            setMessage('')

            setTimeout(() => {
                setShowRequestForm(false)
                setRequestMessage('')
            }, 1500)
        } catch (err) {
            console.error('Session request error:', err)
            setRequestMessage(err.message)
        } finally {
            setSending(false)
        }
    }

    if (loading) {
        return (
            <div className="text-center py-12">
                Loading student profile...
            </div>
        )
    }

    if (error) {
        return (
            <div className="text-center py-12 text-red-500">
                Failed to load profile: {error}
            </div>
        )
    }

    if (!student) {
        return (
            <div className="text-center py-12">
                Student not found
            </div>
        )
    }

    return (
        <>
            <div className="max-w-3xl mx-auto space-y-6">

                {/* BACK */}
                <button
                    onClick={() => navigate('/')}
                    className="text-sm text-plum/60 hover:text-plum"
                >
                    ← Back to matches
                </button>

                {/* PROFILE CARD */}
                <div className="rounded-xl border-2 border-plum bg-white p-6">

                    {/* HEADER */}
                    <div className="flex items-center gap-4 mb-6">

                        {student.avatar_url ? (
                            <img
                                src={student.avatar_url}
                                alt={student.full_name}
                                className="w-20 h-20 rounded-full object-cover"
                            />
                        ) : (
                            <div className="w-20 h-20 rounded-full bg-plum text-paper flex items-center justify-center text-2xl font-bold">
                                {student.full_name?.charAt(0)}
                            </div>
                        )}

                        <div>
                            <h1 className="font-display text-2xl font-bold text-plum">
                                {student.full_name}
                            </h1>

                            {student.college_or_dept && (
                                <p className="text-plum/50 text-sm">
                                    {student.college_or_dept}
                                </p>
                            )}

                            <p className="text-sm mt-1">
                                ⭐ {student.average_rating || 0}{' '}
                                ({student.total_ratings_count || 0} ratings)
                            </p>
                        </div>

                    </div>

                    {/* ABOUT */}
                    {student.bio && (
                        <div className="mb-6">
                            <h2 className="font-bold text-plum mb-2">
                                About
                            </h2>

                            <p className="text-plum/60">
                                {student.bio}
                            </p>
                        </div>
                    )}

                    {/* SKILLS */}
                    <div className="grid sm:grid-cols-2 gap-4">

                        {/* CAN TEACH */}
                        <div className="rounded-lg border border-plum/20 p-4">
                            <h2 className="font-bold text-plum mb-3">
                                Can teach
                            </h2>

                            <div className="flex flex-wrap gap-2">
                                {student.skills_to_teach?.length > 0 ? (
                                    student.skills_to_teach.map((skill, index) => (
                                        <button
                                            key={skill.id ?? index}
                                            type="button"
                                            onClick={() => {
                                                setSelectedSkill(skill)
                                                setShowRequestForm(true)
                                                setRequestMessage('')
                                            }}
                                            className="rounded-full border border-marigold bg-marigold/10 px-3 py-1 text-sm hover:bg-marigold/20 transition-colors"
                                        >
                                            {skill.name} · {skill.proficiency}
                                        </button>
                                    ))
                                ) : (
                                    <p className="text-sm text-plum/40">
                                        No teaching skills listed.
                                    </p>
                                )}
                            </div>

                            <p className="text-xs text-plum/40 mt-3">
                                Click a skill to request a session.
                            </p>
                        </div>

                        {/* WANTS TO LEARN */}
                        <div className="rounded-lg border border-plum/20 p-4">
                            <h2 className="font-bold text-plum mb-3">
                                Wants to learn
                            </h2>

                            <div className="flex flex-wrap gap-2">
                                {student.skills_to_learn?.map((skill, index) => (
                                    <span
                                        key={skill.id ?? index}
                                        className="rounded-full border border-tradeblue bg-tradeblue/10 px-3 py-1 text-sm"
                                    >
                                        {skill.name} · {skill.proficiency}
                                    </span>
                                ))}
                            </div>
                        </div>

                    </div>

                    {/* STATS */}
                    <div className="mt-6 grid grid-cols-2 gap-4">

                        <div className="rounded-lg bg-plum/5 p-4">
                            <p className="text-xs text-plum/50">
                                Sessions completed
                            </p>

                            <p className="text-xl font-bold text-plum">
                                {student.total_sessions_completed || 0}
                            </p>
                        </div>

                        <div className="rounded-lg bg-plum/5 p-4">
                            <p className="text-xs text-plum/50">
                                Points
                            </p>

                            <p className="text-xl font-bold text-plum">
                                {student.points || 0}
                            </p>
                        </div>

                    </div>

                    {/* REQUEST BUTTON */}
                    <div className="mt-6">
                        <button
                            onClick={() => {
                                const firstSkill = student.skills_to_teach?.[0]

                                if (firstSkill) {
                                    setSelectedSkill(firstSkill)
                                    setShowRequestForm(true)
                                    setRequestMessage('')
                                }
                            }}
                            disabled={!student.skills_to_teach?.length}
                            className="w-full rounded-md bg-marigold text-plum font-display font-bold px-5 py-3 shadow-[4px_4px_0_0_var(--color-plum)] hover:-translate-y-0.5 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            Send Session Request →
                        </button>
                    </div>

                </div>
            </div>

            {/* =========================
          SESSION REQUEST MODAL
          ========================= */}
            {showRequestForm && selectedSkill && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-plum/50 p-4">

                    <div className="w-full max-w-md rounded-xl border-2 border-plum bg-paper shadow-[6px_6px_0_0_var(--color-plum)]">

                        {/* MODAL HEADER */}
                        <div className="bg-plum text-paper px-5 py-4 rounded-t-lg">
                            <p className="font-display font-bold text-lg">
                                Send Session Request
                            </p>

                            <p className="font-mono text-[11px] text-paper/60 mt-1">
                                Learn {selectedSkill.name} from {student.full_name}
                            </p>
                        </div>

                        {/* MODAL BODY */}
                        <div className="p-5 space-y-4">

                            {/* SELECTED SKILL */}
                            <div>
                                <label className="block font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                                    Skill
                                </label>

                                <div className="rounded-md border-2 border-plum/15 bg-white px-3 py-2 text-sm">
                                    {selectedSkill.name} · {selectedSkill.proficiency}
                                </div>
                            </div>

                            {/* DAY */}
                            <div>
                                <label className="block font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                                    Day
                                </label>

                                <select
                                    value={day}
                                    onChange={(e) => setDay(e.target.value)}
                                    disabled={sending}
                                    className="w-full rounded-md border-2 border-plum/20 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
                                >
                                    <option>Monday</option>
                                    <option>Tuesday</option>
                                    <option>Wednesday</option>
                                    <option>Thursday</option>
                                    <option>Friday</option>
                                    <option>Saturday</option>
                                    <option>Sunday</option>
                                </select>
                            </div>

                            {/* TIME */}
                            <div className="grid grid-cols-2 gap-3">

                                <div>
                                    <label className="block font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                                        Start time
                                    </label>

                                    <input
                                        type="time"
                                        value={startTime}
                                        onChange={(e) => setStartTime(e.target.value)}
                                        disabled={sending}
                                        className="w-full rounded-md border-2 border-plum/20 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
                                    />
                                </div>

                                <div>
                                    <label className="block font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                                        End time
                                    </label>

                                    <input
                                        type="time"
                                        value={endTime}
                                        onChange={(e) => setEndTime(e.target.value)}
                                        disabled={sending}
                                        className="w-full rounded-md border-2 border-plum/20 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-tradeblue"
                                    />
                                </div>

                            </div>

                            {/* MESSAGE */}
                            <div>
                                <label className="block font-mono text-[11px] uppercase tracking-widest text-plum/50 mb-2">
                                    Message
                                </label>

                                <textarea
                                    value={message}
                                    onChange={(e) => setMessage(e.target.value)}
                                    disabled={sending}
                                    rows={3}
                                    placeholder={`Hey! I'd love to learn ${selectedSkill.name} from you.`}
                                    className="w-full rounded-md border-2 border-plum/20 bg-white px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-tradeblue"
                                />
                            </div>

                            {/* RESPONSE MESSAGE */}
                            {requestMessage && (
                                <div
                                    className={`rounded-md p-3 text-sm ${requestMessage
                                            .toLowerCase()
                                            .includes('successfully')
                                            ? 'bg-green-50 border border-green-200 text-green-600'
                                            : 'bg-red-50 border border-red-200 text-red-600'
                                        }`}
                                >
                                    {requestMessage}
                                </div>
                            )}

                            {/* BUTTONS */}
                            <div className="flex justify-end gap-2 pt-2">

                                <button
                                    onClick={() => {
                                        if (!sending) {
                                            setShowRequestForm(false)
                                            setRequestMessage('')
                                        }
                                    }}
                                    disabled={sending}
                                    className="rounded-md border border-plum/20 px-4 py-2 text-sm font-mono text-plum hover:bg-plum/5 disabled:opacity-50"
                                >
                                    Cancel
                                </button>

                                <button
                                    onClick={sendSessionRequest}
                                    disabled={sending}
                                    className="rounded-md bg-marigold text-plum font-display font-bold px-5 py-2 shadow-[3px_3px_0_0_var(--color-plum)] hover:-translate-y-0.5 transition-transform disabled:opacity-50"
                                >
                                    {sending ? 'Sending...' : 'Send Request'}
                                </button>

                            </div>

                        </div>
                    </div>
                </div>
            )}
        </>
    )
}