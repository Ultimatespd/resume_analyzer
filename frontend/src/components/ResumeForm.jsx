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
      <div className="pieces">
        <div className="piece">
          <label htmlFor="resume">Resume</label>
          {/* The invisible input covers the area, so it takes clicks and drops. */}
          <div className={resume ? 'file-drop has-file' : 'file-drop'}>
            <input
              id="resume"
              type="file"
              accept=".pdf,.md"
              aria-describedby="resume-hint"
              onChange={(event) => setResume(event.target.files[0] ?? null)}
            />
            <p className="file-name">
              {resume ? resume.name : 'Choose a file or drop it here'}
            </p>
            <p id="resume-hint" className="hint">
              {resume
                ? 'Choose or drop another file to replace it'
                : 'PDF or Markdown, up to 5 MB'}
            </p>
          </div>
        </div>
        <div className="piece">
          <label htmlFor="job-description">Job description</label>
          <textarea
            id="job-description"
            rows={10}
            placeholder="Paste the job description here"
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
          />
        </div>
      </div>
      <button type="submit" className="primary" disabled={loading}>
        {loading ? 'Analyzing…' : 'Analyze resume'}
      </button>
    </form>
  )
}
