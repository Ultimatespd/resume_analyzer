import { useState } from 'react'
import { pingGemini } from '../api/gemini.js'

export default function GeminiPing() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function handleClick() {
    setLoading(true)
    setResult(null)
    setError(null)
    try {
      setResult(await pingGemini())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="wrap connection">
      <p>Check that the backend can reach the Gemini API.</p>
      <button type="button" onClick={handleClick} disabled={loading}>
        {loading ? 'Pinging…' : 'Ping Gemini'}
      </button>
      {result && (
        <p role="status">
          {result.message} <small>({result.model})</small>
        </p>
      )}
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
    </section>
  )
}
