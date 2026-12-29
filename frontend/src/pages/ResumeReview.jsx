import { useState } from 'react'
import { analyzeResume, getAnalysis } from '../api/resume.js'
import AnalysisHistory from '../components/AnalysisHistory.jsx'
import AnalysisReport from '../components/AnalysisReport.jsx'
import GeminiPing from '../components/GeminiPing.jsx'
import ResumeForm from '../components/ResumeForm.jsx'

export default function ResumeReview() {
  const [loading, setLoading] = useState(false)
  const [status, setStatus] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [error, setError] = useState(null)
  const [historyKey, setHistoryKey] = useState(0)

  async function showAnalysis(load, loadingMessage, doneMessage) {
    setAnalysis(null)
    setError(null)
    setStatus(loadingMessage)
    setLoading(true)
    try {
      setAnalysis(await load())
      setStatus(doneMessage)
    } catch (err) {
      setError(err.message)
      setStatus('')
    } finally {
      setLoading(false)
    }
  }

  async function handleSubmit(resume, jobDescription) {
    if (!resume) {
      setAnalysis(null)
      setStatus('')
      setError('Choose a resume file to analyze.')
      return
    }
    await showAnalysis(
      () => analyzeResume(resume, jobDescription),
      'Analyzing your resume…',
      'Analysis complete.',
    )
    setHistoryKey((key) => key + 1)
  }

  function handleOpen(id) {
    showAnalysis(
      () => getAnalysis(id),
      'Opening the analysis…',
      'Showing a past analysis.',
    )
  }

  return (
    <main>
      <div className="wrap">
        <header>
          <h1>Resume Analyzer</h1>
          <p>
            Add your resume and a job description to see how well they fit, and
            what to change.
          </p>
        </header>
        <ResumeForm loading={loading} onSubmit={handleSubmit} />
        {/* Always mounted so screen readers announce changes to its text. */}
        <p role="status">{status}</p>
        {error && (
          <p role="alert" className="error">
            {error}
          </p>
        )}
      </div>
      {analysis && <AnalysisReport analysis={analysis} />}
      <AnalysisHistory
        refreshKey={historyKey}
        disabled={loading}
        onOpen={handleOpen}
      />
      <GeminiPing />
    </main>
  )
}
