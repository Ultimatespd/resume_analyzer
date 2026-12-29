import { useEffect, useState } from 'react'
import { listAnalyses } from '../api/resume.js'

// Change `refreshKey` to reload the list.
export default function AnalysisHistory({ refreshKey, disabled, onOpen }) {
  const [analyses, setAnalyses] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false
    listAnalyses().then(
      (result) => {
        if (ignore) return
        setAnalyses(result)
        setError(null)
      },
      (err) => {
        if (!ignore) setError(err.message)
      },
    )
    return () => {
      ignore = true
    }
  }, [refreshKey])

  return (
    <section className="wrap">
      <h2>Past analyses</h2>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {analyses === null && !error && <p>Loading past analyses…</p>}
      {analyses?.length === 0 && (
        <p>No saved analyses yet. Each resume you analyze is kept here.</p>
      )}
      <ul className="history">
        {analyses?.map((item) => (
          <li key={item.id}>
            <button
              type="button"
              disabled={disabled}
              onClick={() => onOpen(item.id)}
            >
              <span className="history-score">
                {item.score}
                <span className="visually-hidden"> out of 100</span>
              </span>
              <span className="history-text">
                <span className="history-name">{item.resume_filename}</span>
                <span className="history-preview">
                  {item.job_description_preview}
                </span>
              </span>
              <time dateTime={item.created_at}>
                {new Date(item.created_at).toLocaleString([], {
                  dateStyle: 'medium',
                  timeStyle: 'short',
                })}
              </time>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
