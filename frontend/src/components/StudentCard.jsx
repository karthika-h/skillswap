import { ArrowRightLeft } from 'lucide-react'
import SkillTag from './SkillTag'
import RatingStars from './RatingStars'

export default function StudentCard({ student, onViewProfile, index = 0 }) {
  const { name, year, teaches, learns, rating, ratingCount, matchScore } = student

  return (
    <div
      className="animate-card-in relative rounded-lg border-2 border-plum bg-paper shadow-[4px_4px_0_0_var(--color-plum)] transition-transform hover:-translate-y-1 hover:shadow-[7px_7px_0_0_var(--color-plum)] group"
      style={{ animationDelay: `${index * 80}ms` }}
    >
      {/* torn stamp header */}
      <div className="torn-edge bg-plum text-paper px-4 pt-3 pb-4 rounded-t-md">
        <div className="flex items-start justify-between">
          <div>
            <p className="font-display text-lg font-bold leading-tight">{name}</p>
            <p className="font-mono text-[11px] text-paper/60">{year}</p>
          </div>
          {matchScore != null && (
            <div className="flex flex-col items-center rounded-md bg-marigold text-plum px-2 py-1 transition-transform group-hover:scale-110 group-hover:-rotate-3">
              <span className="font-display text-sm font-bold leading-none">{matchScore}%</span>
              <span className="font-mono text-[9px] uppercase tracking-wide">match</span>
            </div>
          )}
        </div>
      </div>

      <div className="p-4 space-y-3">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-widest text-plum/50 mb-1.5 flex items-center gap-1">
            Teaches
          </p>
          <div className="flex flex-wrap gap-1.5">
            {teaches.map((s) => (
              <SkillTag key={s.label} label={s.label} level={s.level} kind="teach" />
            ))}
          </div>
        </div>

        <div className="flex items-center gap-2 py-0.5">
          <div className="h-px flex-1 bg-plum/15" />
          <ArrowRightLeft size={13} className="text-plum/40" />
          <div className="h-px flex-1 bg-plum/15" />
        </div>

        <div>
          <p className="font-mono text-[10px] uppercase tracking-widest text-plum/50 mb-1.5">
            Wants to learn
          </p>
          <div className="flex flex-wrap gap-1.5">
            {learns.map((s) => (
              <SkillTag key={s.label} label={s.label} level={s.level} kind="learn" />
            ))}
          </div>
        </div>

        <div className="flex items-center justify-between pt-2 border-t border-dashed border-plum/20">
          <RatingStars value={rating} count={ratingCount} />
          <button
            onClick={onViewProfile}
            className="font-mono text-xs font-semibold text-tradeblue hover:underline underline-offset-2"
          >
            View profile →
          </button>
        </div>
      </div>
    </div>
  )
}
