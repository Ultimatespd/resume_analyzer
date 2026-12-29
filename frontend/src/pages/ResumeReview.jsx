import { useState } from 'react'
import { analyzeResume } from '../api/resume.js'
import AnalysisReport from '../components/AnalysisReport.jsx'
import GeminiPing from '../components/GeminiPing.jsx'
import ResumeForm from '../components/ResumeForm.jsx'

export default function ResumeReview() {
  const [loading, setLoading] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const [error, setError] = useState(null)

  async function handleSubmit(resume, jobDescription) {
    setAnalysis(null)
    setError(null)
    if (!resume) {
      setError('Choose a resume file to analyze.')
      return
    }

    setLoading(true)
    try {
      setAnalysis(await analyzeResume(resume, jobDescription))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <h1>Resume Analyzer</h1>
      <ResumeForm loading={loading} onSubmit={handleSubmit} />
      {/* Always mounted so screen readers announce changes to its text. */}
      <p role="status">
        {loading && 'Analyzing your resume…'}
        {analysis && 'Analysis complete.'}
      </p>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {analysis && <AnalysisReport analysis={analysis} />}
      <hr />
      <GeminiPing />
    </main>
  )
}
