import { Star } from 'lucide-react'

export default function RatingStars({ value = 0, count, size = 14 }) {
  return (
    <span className="inline-flex items-center gap-1 font-mono text-xs text-plum/70">
      <span className="inline-flex items-center gap-0.5">
        {[1, 2, 3, 4, 5].map((n) => (
          <Star
            key={n}
            size={size}
            className={n <= Math.round(value) ? 'fill-marigold-deep text-marigold-deep' : 'text-plum/20'}
          />
        ))}
      </span>
      <span>{value.toFixed(1)}{count != null && ` (${count})`}</span>
    </span>
  )
}
