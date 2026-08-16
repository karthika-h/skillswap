import { Clock, Check, X } from 'lucide-react'

const STATUS_STYLES = {
  pending: 'bg-marigold/20 text-marigold-deep border-marigold-deep',
  accepted: 'bg-tradeblue/10 text-tradeblue border-tradeblue',
  completed: 'bg-plum/10 text-plum border-plum/40',
  declined: 'bg-coral/10 text-coral border-coral',
}

export default function SessionCard({ session, onAccept, onDecline }) {
  const { withName, skill, time, status } = session
  return (
    <div className="flex items-center justify-between gap-4 rounded-lg border border-plum/15 bg-white px-4 py-3">
      <div className="min-w-0">
        <p className="font-display font-semibold text-sm text-plum truncate">
          {skill} <span className="font-body font-normal text-plum/50">with {withName}</span>
        </p>
        <p className="font-mono text-[11px] text-plum/50 flex items-center gap-1 mt-0.5">
          <Clock size={11} /> {time}
        </p>
      </div>

      <div className="flex items-center gap-2 shrink-0">
        <span className={`font-mono text-[10px] uppercase tracking-wide px-2 py-1 rounded-full border ${STATUS_STYLES[status]}`}>
          {status}
        </span>
        {status === 'pending' && onAccept && (
          <div className="flex gap-1">
            <button onClick={onAccept} className="p-1.5 rounded-md bg-tradeblue text-white hover:opacity-90">
              <Check size={13} />
            </button>
            <button onClick={onDecline} className="p-1.5 rounded-md bg-plum/10 text-plum hover:bg-plum/20">
              <X size={13} />
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
