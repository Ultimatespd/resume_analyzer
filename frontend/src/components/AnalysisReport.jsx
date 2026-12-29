const CATEGORY_LABELS = {
  missing_keywords: 'Missing keywords',
  phrasing: 'Phrasing',
  skill_gap: 'Skill gap',
  formatting: 'Formatting',
}

export default function AnalysisReport({ analysis }) {
  return (
    <section role="status">
      <h2>Fitment score: {analysis.score}/100</h2>
      <p>{analysis.summary}</p>
      <h3>Recommendations</h3>
      <ul>
        {analysis.recommendations.map(({ category, text }, index) => (
          <li key={index}>
            <strong>{CATEGORY_LABELS[category]}:</strong> {text}
          </li>
        ))}
      </ul>
    </section>
  )
}
