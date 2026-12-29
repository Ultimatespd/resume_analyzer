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
    <section>
      <h2>Past analyses</h2>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {analyses === null && !error && <p>Loading past analyses…</p>}
      {analyses?.length === 0 && <p>No saved analyses yet.</p>}
      <ul className="history">
        {analyses?.map((item) => (
          <li key={item.id}>
            <button
              type="button"
              disabled={disabled}
              onClick={() => onOpen(item.id)}
            >
              <strong>{item.score}/100</strong> {item.resume_filename}
              <small>
                {new Date(item.created_at).toLocaleString()} ·{' '}
                {item.job_description_preview}
              </small>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
