import { useEffect, useRef } from 'react'
import RecommendationGroups from './RecommendationGroups.jsx'
import ScoreTape from './ScoreTape.jsx'

// Shows a new analysis, or a saved one, which also has its source details.
export default function AnalysisReport({ analysis }) {
  const sectionRef = useRef(null)

  // The report can be off screen when it is opened from a long history list.
  useEffect(() => {
    sectionRef.current.scrollIntoView({ block: 'start' })
  }, [analysis])

  return (
    <section ref={sectionRef} aria-labelledby="report-heading">
      <div className="cloth">
        <div className="wrap">
          <h2 id="report-heading" className="score">
            <span className="score-label">Fitment score</span>{' '}
            <span className="score-value">{analysis.score}</span>{' '}
            <span className="score-label">out of 100</span>
          </h2>
          <ScoreTape score={analysis.score} />
          <p className="summary">{analysis.summary}</p>
          {analysis.created_at && (
            <div className="source">
              <p>
                {analysis.resume_filename}, analyzed{' '}
                {new Date(analysis.created_at).toLocaleString()}
              </p>
              <details>
                <summary>Job description</summary>
                <p className="job-description">{analysis.job_description}</p>
              </details>
            </div>
          )}
        </div>
      </div>
      {analysis.saved === false && (
        <div className="wrap">
          <p role="alert" className="error">
            This analysis was not saved, so it will not appear in your past
            analyses. Copy anything you want to keep.
          </p>
        </div>
      )}
      <RecommendationGroups recommendations={analysis.recommendations} />
    </section>
  )
}
