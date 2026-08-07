import { useEffect, useMemo, useState, type FormEvent } from 'react'
import axios from 'axios'
import './App.css'
import type { ApplicationPayload, ApplicationRecord, ConsentPayload, ConsentRecord, DashboardSummary, HealthStatus, UnderwritingReport } from './types'

const emptyApplication: ApplicationPayload = {
  product_type: 'personal_loan',
  requested_amount: 15000,
  loan_term_months: 24,
  purpose: 'debt_consolidation',
  monthly_income: 5000,
  existing_monthly_debt: 300,
  credit_score: 720,
  employment_months: 36,
  email_age_months: 48,
  device_consistency: 0.92,
  professional_score: 0.78,
}

const emptyConsent: ConsentPayload = {
  consent_type: 'data_share',
  granted: true,
  purpose: 'risk_assessment',
}

function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [token, setToken] = useState<string | null>(null)
  const [applications, setApplications] = useState<ApplicationRecord[]>([])
  const [consents, setConsents] = useState<ConsentRecord[]>([])
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [report, setReport] = useState<UnderwritingReport | null>(null)
  const [selectedApplicationId, setSelectedApplicationId] = useState<string | null>(null)
  const [form, setForm] = useState<ApplicationPayload>(emptyApplication)
  const [consentForm, setConsentForm] = useState<ConsentPayload>(emptyConsent)
  const [statusMessage, setStatusMessage] = useState('')

  useEffect(() => {
    axios
      .get<HealthStatus>('/api/health')
      .then((response) => setHealth(response.data))
      .catch(() => setHealth({ status: 'offline', service: 'backend' }))
  }, [])

  const login = async () => {
    const email = 'demo@example.com'
    const password = 'StrongPass123!'

    try {
      const response = await axios.post('/api/auth/login', { email, password })
      setToken(response.data.access_token)
      setStatusMessage('Signed in successfully.')
      await refreshData(response.data.access_token)
    } catch (error: unknown) {
      try {
        await axios.post('/api/auth/register', {
          email,
          password,
          full_name: 'Demo User',
          role: 'customer',
        })
        const response = await axios.post('/api/auth/login', { email, password })
        setToken(response.data.access_token)
        setStatusMessage('Signed in successfully.')
        await refreshData(response.data.access_token)
      } catch {
        const detail = axios.isAxiosError(error) ? error.response?.data?.detail : 'Login failed.'
        setStatusMessage(typeof detail === 'string' ? detail : 'Login failed. Make sure the backend is running.')
      }
    }
  }

  const refreshData = async (authToken: string) => {
    const headers = { Authorization: `Bearer ${authToken}` }

    try {
      const [applicationsResponse, consentsResponse, summaryResponse] = await Promise.all([
        axios.get<ApplicationRecord[]>('/api/applications', { headers }),
        axios.get<ConsentRecord[]>('/api/consents', { headers }),
        axios.get<DashboardSummary>('/api/dashboard/summary', { headers }),
      ])

      setApplications(applicationsResponse.data)
      setConsents(consentsResponse.data)
      setSummary(summaryResponse.data)

      const reportId = selectedApplicationId ?? applicationsResponse.data[0]?.id
      if (reportId) await loadReport(reportId, authToken)
      else setReport(null)
    } catch {
      setStatusMessage('Unable to load underwriting data.')
    }
  }

  const loadReport = async (applicationId: string, authToken = token) => {
    if (!authToken) return
    try {
      const response = await axios.get<UnderwritingReport>(`/api/applications/${applicationId}/report`, { headers: { Authorization: `Bearer ${authToken}` } })
      setReport(response.data)
      setSelectedApplicationId(applicationId)
    } catch (error) {
      setReport(null)
      const detail = axios.isAxiosError(error) ? error.response?.data?.detail : null
      setStatusMessage(typeof detail === 'string' ? `Report unavailable: ${detail}` : 'Report unavailable. Refresh and try again.')
    }
  }

  const submitApplication = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token) {
      setStatusMessage('Sign in before creating an application.')
      return
    }

    try {
      const response = await axios.post<ApplicationRecord>('/api/applications', form, {
        headers: { Authorization: `Bearer ${token}` },
      })
      setApplications((current) => [response.data, ...current])

      await loadReport(response.data.id, token)

      setStatusMessage(`Application created: ${response.data.product_type}`)
    } catch {
      setStatusMessage('Application creation failed.')
    }
  }

  const submitConsent = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token) {
      setStatusMessage('Sign in before recording consent.')
      return
    }

    try {
      const response = await axios.post<ConsentRecord>('/api/consents', consentForm, {
        headers: { Authorization: `Bearer ${token}` },
      })
      setConsents((current) => [response.data, ...current])
      setStatusMessage(`Consent recorded: ${response.data.consent_type}`)
    } catch {
      setStatusMessage('Consent submission failed.')
    }
  }

  const totalApproved = useMemo(() => summary?.approved_count ?? 0, [summary])

  return (
    <main className="app-shell">
      <section className="hero-card">
        <div className="hero-copy">
          <p className="eyebrow">AI Dynamic Underwriting</p>
          <h1>Risk intelligence for modern lending teams.</h1>
          <p className="hero-text">
            A clean, modular platform for combining alternative data, explainable ML,
            fraud signals, and human review workflows.
          </p>
          <div className="hero-actions">
            <a className="primary-link" href="http://localhost:8000/docs">
              Open API Docs
            </a>
            <button className="secondary-link" type="button" onClick={login}>
              {token ? 'Refresh workspace' : 'Sign in demo'}
            </button>
            <span className="status-pill">Backend: {health?.status ?? 'checking...'}</span>
          </div>
          {statusMessage ? <p className="status-message">{statusMessage}</p> : null}
        </div>

        <div className="dashboard-grid">
          <article className="panel-card">
            <h2>Workspace summary</h2>
            <p>Applications: {summary?.applications_total ?? 0}</p>
            <p>Approved: {totalApproved}</p>
          </article>

          <article className="panel-card">
            <h2>Latest underwriting report</h2>
            {report ? (
              <div className="stacked-form">
                <div className="score-row">
                  <div><span>Risk</span><strong>{report.risk_score.toFixed(0)}</strong></div>
                  <div><span>Fraud</span><strong>{report.fraud_score.toFixed(0)}</strong></div>
                  <div><span>Trust</span><strong>{report.alternative_trust_score.toFixed(0)}</strong></div>
                </div>
                <p><strong>Decision:</strong> {report.decision} <span className={`risk-band ${report.risk_band}`}>{report.risk_band}</span></p>
                <p><strong>Reason:</strong> {report.reason}</p>
                <p><strong>Explanation:</strong> {report.explanation_summary}</p>
                <p><strong>Key factors:</strong> {report.contributing_factors.join(' • ') || 'No factors available'}</p>
                {report.fraud_reasons.length > 0 ? <p><strong>Fraud signals:</strong> {report.fraud_reasons.join(' • ')}</p> : <p><strong>Fraud signals:</strong> None detected</p>}
                <p><small>Model: {report.model_version} • Product: {report.product_type} • ${report.requested_amount}</small></p>
              </div>
            ) : (
              <p>No report generated yet. Create an application to see the AI underwriting result.</p>
            )}
          </article>

          <article className="panel-card">
            <h2>Create application</h2>
            <form className="stacked-form" onSubmit={submitApplication}>
              <input
                value={form.product_type}
                onChange={(event) => setForm({ ...form, product_type: event.target.value })}
                placeholder="Product type"
              />
              <input
                type="number"
                value={form.requested_amount}
                onChange={(event) => setForm({ ...form, requested_amount: Number(event.target.value) })}
                placeholder="Requested amount"
              />
              <input
                type="number"
                value={form.loan_term_months}
                onChange={(event) => setForm({ ...form, loan_term_months: Number(event.target.value) })}
                placeholder="Loan term (months)"
              />
              <input
                value={form.purpose}
                onChange={(event) => setForm({ ...form, purpose: event.target.value })}
                placeholder="Purpose"
              />
              <div className="input-row">
                <input type="number" value={form.monthly_income} onChange={(event) => setForm({ ...form, monthly_income: Number(event.target.value) })} placeholder="Monthly income" />
                <input type="number" value={form.existing_monthly_debt} onChange={(event) => setForm({ ...form, existing_monthly_debt: Number(event.target.value) })} placeholder="Monthly debt" />
              </div>
              <div className="input-row">
                <input type="number" value={form.credit_score ?? ''} onChange={(event) => setForm({ ...form, credit_score: Number(event.target.value) || undefined })} placeholder="Credit score (optional)" />
                <input type="number" value={form.employment_months} onChange={(event) => setForm({ ...form, employment_months: Number(event.target.value) })} placeholder="Employment months" />
              </div>
              <button className="primary-link" type="submit">Create application</button>
            </form>
          </article>

          <article className="panel-card">
            <h2>Capture consent</h2>
            <form className="stacked-form" onSubmit={submitConsent}>
              <input
                value={consentForm.consent_type}
                onChange={(event) => setConsentForm({ ...consentForm, consent_type: event.target.value })}
                placeholder="Consent type"
              />
              <input
                value={consentForm.purpose}
                onChange={(event) => setConsentForm({ ...consentForm, purpose: event.target.value })}
                placeholder="Purpose"
              />
              <label className="checkbox-row">
                <input
                  type="checkbox"
                  checked={consentForm.granted}
                  onChange={(event) => setConsentForm({ ...consentForm, granted: event.target.checked })}
                />
                Granted
              </label>
              <button className="primary-link" type="submit">Record consent</button>
            </form>
          </article>
        </div>

        <div className="feature-grid">
          <article className="feature-card">
            <h2>Recent applications</h2>
            <ul>
              {applications.length === 0 ? <li>No applications yet.</li> : applications.map((application) => (
                <li key={application.id}><button className={selectedApplicationId === application.id ? 'application-item selected' : 'application-item'} onClick={() => loadReport(application.id)}>{application.product_type} • ${application.requested_amount} <small>{new Date(application.created_at).toLocaleDateString()}</small></button></li>
              ))}
            </ul>
          </article>
          <article className="feature-card">
            <h2>Recent consents</h2>
            <ul>
              {consents.length === 0 ? <li>No consents yet.</li> : consents.map((consent) => (
                <li key={consent.id}>{consent.consent_type} • {consent.granted ? 'Granted' : 'Denied'}</li>
              ))}
            </ul>
          </article>
          <article className="feature-card">
            <h2>Enterprise foundation</h2>
            <p>FastAPI, SQLAlchemy, PostgreSQL, Docker, and React form the scalable core.</p>
          </article>
        </div>
      </section>
    </main>
  )
}

export default App
