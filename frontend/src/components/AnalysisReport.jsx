import { useEffect, useRef } from 'react'

const CATEGORY_LABELS = {
  missing_keywords: 'Missing keywords',
  phrasing: 'Phrasing',
  skill_gap: 'Skill gap',
  formatting: 'Formatting',
}

// Shows a new analysis, or a saved one, which also has its source details.
export default function AnalysisReport({ analysis }) {
  const sectionRef = useRef(null)

  // The report can be off screen when it is opened from a long history list.
  useEffect(() => {
    sectionRef.current.scrollIntoView({ block: 'nearest' })
  }, [analysis])

  return (
    <section ref={sectionRef}>
      <h2>Fitment score: {analysis.score}/100</h2>
      {analysis.saved === false && (
        <p role="alert" className="error">
          This analysis was not saved, so it will not appear in your past
          analyses. Copy anything you want to keep.
        </p>
      )}
      {analysis.created_at && (
        <>
          <p>
            {analysis.resume_filename}, analyzed{' '}
            {new Date(analysis.created_at).toLocaleString()}
          </p>
          <details>
            <summary>Job description</summary>
            <p className="job-description">{analysis.job_description}</p>
          </details>
        </>
      )}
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
