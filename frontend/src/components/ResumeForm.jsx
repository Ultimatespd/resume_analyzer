import { useState } from 'react'

export default function ResumeForm({ loading, onSubmit }) {
  const [resume, setResume] = useState(null)
  const [jobDescription, setJobDescription] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    onSubmit(resume, jobDescription)
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="resume">Resume (PDF or Markdown, up to 5 MB)</label>
      <input
        id="resume"
        type="file"
        accept=".pdf,.md"
        onChange={(event) => setResume(event.target.files[0] ?? null)}
      />
      <label htmlFor="job-description">Job description</label>
      <textarea
        id="job-description"
        rows={10}
        placeholder="Paste the job description here"
        value={jobDescription}
        onChange={(event) => setJobDescription(event.target.value)}
      />
      <button type="submit" disabled={loading}>
        {loading ? 'Analyzing…' : 'Analyze resume'}
      </button>
    </form>
  )
}
