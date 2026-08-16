export default function SkillTag({ label, kind = 'teach', level }) {
  const isTeach = kind === 'teach'
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-mono font-semibold border ${
        isTeach
          ? 'bg-marigold/20 border-marigold-deep text-plum'
          : 'bg-tradeblue/10 border-tradeblue text-tradeblue'
      }`}
    >
      {label}
      {level && <span className="opacity-60">· {level}</span>}
    </span>
  )
}
