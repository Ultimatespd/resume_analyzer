import { request } from './client.js'

export function analyzeResume(resume, jobDescription) {
  const form = new FormData()
  form.append('resume', resume)
  form.append('job_description', jobDescription)
  return request('/analyze', { method: 'POST', body: form })
}
