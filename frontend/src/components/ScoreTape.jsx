const TICKS = Array.from({ length: 99 }, (_, index) => index + 1)

function tickKind(value) {
  if (value % 10 === 0) return 'major'
  return value % 5 === 0 ? 'mid' : 'minor'
}

const TICK_HEIGHTS = { major: 22, mid: 16, minor: 9 }

function TapeMarks() {
  return (
    <svg className="tape-marks">
      {TICKS.map((value) => {
        const kind = tickKind(value)
        return (
          <line
            key={value}
            className={`tick-${kind}`}
            x1={`${value}%`}
            x2={`${value}%`}
            y1="0"
            y2={TICK_HEIGHTS[kind]}
          />
        )
      })}
      {TICKS.filter((value) => value % 10 === 0).map((value) => (
        <text
          key={value}
          className={value % 20 === 0 ? undefined : 'odd-ten'}
          x={`${value}%`}
          y="48"
        >
          {value}
        </text>
      ))}
    </svg>
  )
}

// A tape measure pulled out to the score. The marks past its end show the gap
// to 100. Decorative: the score is also shown as text.
export default function ScoreTape({ score }) {
  return (
    <div className="tape" style={{ '--pull': `${score}%` }} aria-hidden="true">
      <TapeMarks />
      <div className="tape-pulled">
        <TapeMarks />
      </div>
      <span className="tape-end" />
    </div>
  )
}
