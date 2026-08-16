import { Flame, Award, Sparkles } from 'lucide-react'

const ICONS = { flame: Flame, award: Award, sparkles: Sparkles }

export default function Badge({ label, icon = 'award' }) {
  const Icon = ICONS[icon] || Award
  return (
    <span className="inline-flex items-center gap-1.5 rounded-md bg-plum text-paper px-2.5 py-1 text-[11px] font-mono font-semibold uppercase tracking-wide">
      <Icon size={12} className="text-marigold" />
      {label}
    </span>
  )
}
