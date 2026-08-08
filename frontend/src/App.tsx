import { useEffect, useMemo, useState, type FormEvent } from 'react'
import axios from 'axios'
import './App.css'
import type { ApplicationPayload, ApplicationRecord, AuditEvent, ConsentPayload, ConsentRecord, DashboardSummary, HealthStatus, StorageSummary, SystemStatus, UnderwritingReport } from './types'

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
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null)
  const [storage, setStorage] = useState<StorageSummary | null>(null)
  const [report, setReport] = useState<UnderwritingReport | null>(null)
  const [selectedApplicationId, setSelectedApplicationId] = useState<string | null>(null)
  const [form, setForm] = useState<ApplicationPayload>(emptyApplication)
  const [consentForm, setConsentForm] = useState<ConsentPayload>(emptyConsent)
  const [statusMessage, setStatusMessage] = useState('')
  const [events, setEvents] = useState<AuditEvent[]>([])
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [isRegistering, setIsRegistering] = useState(false)
  const [activePage, setActivePage] = useState<'workspace' | 'operations'>('workspace')

  useEffect(() => {
    axios
      .get<HealthStatus>('/api/health')
      .then((response) => setHealth(response.data))
      .catch(() => setHealth({ status: 'offline', service: 'backend' }))
  }, [])

  useEffect(() => {
    if (!token) return
    const interval = window.setInterval(() => { void refreshData(token) }, 5000)
    return () => window.clearInterval(interval)
  }, [token, selectedApplicationId])

  useEffect(() => {
    if (!token) return
    void refreshSystemStatus(token)
    const interval = window.setInterval(() => { void refreshSystemStatus(token) }, 30000)
    return () => window.clearInterval(interval)
  }, [token])

  const login = async (event?: FormEvent) => {
    event?.preventDefault()
    try {
      if (isRegistering) await axios.post('/api/auth/register', { email, password, full_name: fullName, role: 'customer' })
      const response = await axios.post('/api/auth/login', { email, password })
      setToken(response.data.access_token)
      setStatusMessage('Signed in successfully.')
      await refreshData(response.data.access_token)
    } catch (error: unknown) {
      const detail = axios.isAxiosError(error) ? error.response?.data?.detail : 'Login failed.'
      setStatusMessage(typeof detail === 'string' ? detail : 'Login failed. Make sure the backend is running.')
    }
  }

  const refreshData = async (authToken: string) => {
    const headers = { Authorization: `Bearer ${authToken}` }

    try {
      const [applicationsResponse, consentsResponse, summaryResponse, eventsResponse, storageResponse] = await Promise.all([
        axios.get<ApplicationRecord[]>('/api/applications', { headers }),
        axios.get<ConsentRecord[]>('/api/consents', { headers }),
        axios.get<DashboardSummary>('/api/dashboard/summary', { headers }),
        axios.get<AuditEvent[]>('/api/records/events', { headers }),
        axios.get<StorageSummary>('/api/records/storage', { headers }),
      ])

      setApplications(applicationsResponse.data)
      setConsents(consentsResponse.data)
      setSummary(summaryResponse.data)
      setEvents(eventsResponse.data)
      setStorage(storageResponse.data)

      const reportId = selectedApplicationId ?? applicationsResponse.data[0]?.id
      if (reportId) await loadReport(reportId, authToken)
      else setReport(null)
    } catch {
      setStatusMessage('Unable to load underwriting data.')
    }
  }

  const refreshSystemStatus = async (authToken: string) => {
    try {
      const response = await axios.get<SystemStatus>('/api/system/status', { headers: { Authorization: `Bearer ${authToken}` }, timeout: 6000 })
      setSystemStatus(response.data)
    } catch {
      setSystemStatus(null)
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
      setStatusMessage('Manager agent is coordinating validation, privacy, ML risk, fraud, and explanation agents…')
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

  if (!token) return (
    <main className="app-shell"><section className="hero-card auth-card"><p className="eyebrow">AI Dynamic Underwriting</p><h1>{isRegistering ? 'Create your secure workspace' : 'Sign in to your workspace'}</h1><p className="hero-text">Your profile is separate from every other customer. Application data is encrypted before it is stored.</p><form className="stacked-form" onSubmit={login}>
      {isRegistering && <><label>Full name<input required value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Your full name" /></label></>}
      <label>Email address<input required type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" /></label>
      <label>Password<input required type="password" minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="At least 8 characters" /></label>
      <button className="primary-link" type="submit">{isRegistering ? 'Create account' : 'Sign in'}</button>
      <button className="secondary-link" type="button" onClick={() => setIsRegistering(!isRegistering)}>{isRegistering ? 'Already have an account?' : 'Create an account'}</button>
    </form>{statusMessage && <p className="status-message">{statusMessage}</p>}</section></main>
  )

  return (
    <main className={`app-shell ${activePage}-page`}>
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
            <button className="secondary-link" type="button" onClick={() => refreshData(token)}>Refresh workspace</button>
            <button className="secondary-link" type="button" onClick={() => { setToken(null); setReport(null) }}>Sign out</button>
            <span className="status-pill">Backend: {health?.status ?? 'checking...'}</span>
          </div>
          <nav className="page-nav" aria-label="Workspace navigation">
            <button className={activePage === 'workspace' ? 'nav-tab active' : 'nav-tab'} type="button" onClick={() => setActivePage('workspace')}>Applications</button>
            <button className={activePage === 'operations' ? 'nav-tab active' : 'nav-tab'} type="button" onClick={() => setActivePage('operations')}>Operations & logs</button>
          </nav>
          {statusMessage ? <p className="status-message">{statusMessage}</p> : null}
        </div>

        <div className="dashboard-grid">
          <article className="panel-card workspace-only">
            <h2>Workspace summary</h2>
            <p>Applications: {summary?.applications_total ?? 0}</p>
            <p>Approved: {totalApproved}</p>
          </article>

          <article className="panel-card flow-panel operations-only">
            <h2>Live platform status</h2>
            <p className="flow-caption">Checked independently every 30 seconds. Status checks never block reports.</p>
            <ul className="flow-statuses">
              {(['agents', 'ml', 'ollama', 'encryption', 'database'] as const).map((flow) => {
                const check = systemStatus?.[flow]
                return <li key={flow}><span className={check?.status === 'operational' ? 'flow-dot ready' : 'flow-dot'} /> <strong>{flow === 'ml' ? 'ML scoring' : flow}</strong><small>{check?.detail ?? 'Checking…'}</small></li>
              })}
            </ul>
          </article>

          <article className="panel-card operations-only">
            <h2>Protected data storage</h2>
            <p><strong>{applications.length}</strong> application records saved for this user</p>
            <p><strong>{storage?.encrypted_records ?? 0}</strong> encrypted profile records at rest</p>
            <p><strong>{storage?.audit_events ?? 0}</strong> immutable activity records</p>
            <p className="flow-caption">Sensitive profile values are encrypted before persistence and are never displayed here.</p>
          </article>

          <article className="panel-card workspace-only">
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
                <p><strong>Explanation engine:</strong> <span className={report.narrative_source.startsWith('ollama:') ? 'engine-badge ollama' : 'engine-badge fallback'}>{report.narrative_source.startsWith('ollama:') ? `Ollama · ${report.narrative_source.slice('ollama:'.length)}` : 'Deterministic fallback'}</span></p>
                <p><strong>Key factors:</strong> {report.contributing_factors.join(' • ') || 'No factors available'}</p>
                {report.fraud_reasons.length > 0 ? <p><strong>Fraud signals:</strong> {report.fraud_reasons.join(' • ')}</p> : <p><strong>Fraud signals:</strong> None detected</p>}
                <p><small>Model: {report.model_version} • Product: {report.product_type} • ${report.requested_amount}</small></p>
              </div>
            ) : (
              <p>No report generated yet. Create an application to see the AI underwriting result.</p>
            )}
          </article>

          <article className="panel-card workspace-only">
            <h2>Create application</h2>
            <form className="stacked-form" onSubmit={submitApplication}>
              <label>Loan purpose<input
                value={form.product_type}
                onChange={(event) => setForm({ ...form, product_type: event.target.value })}
                placeholder="Product type"
              /></label>
              <label>Requested amount<input
                type="number"
                value={form.requested_amount}
                onChange={(event) => setForm({ ...form, requested_amount: Number(event.target.value) })}
                placeholder="Requested amount"
              /></label>
              <label>Loan term (months)<input
                type="number"
                value={form.loan_term_months}
                onChange={(event) => setForm({ ...form, loan_term_months: Number(event.target.value) })}
                placeholder="Loan term (months)"
              /></label>
              <label>Purpose of loan<input
                value={form.purpose}
                onChange={(event) => setForm({ ...form, purpose: event.target.value })}
                placeholder="Purpose"
              /></label>
              <div className="input-row">
                <label>Monthly income<input type="number" value={form.monthly_income} onChange={(event) => setForm({ ...form, monthly_income: Number(event.target.value) })} /></label>
                <label>Existing monthly debt<input type="number" value={form.existing_monthly_debt} onChange={(event) => setForm({ ...form, existing_monthly_debt: Number(event.target.value) })} /></label>
              </div>
              <div className="input-row">
                <label>Credit score (optional)<input type="number" value={form.credit_score ?? ''} onChange={(event) => setForm({ ...form, credit_score: Number(event.target.value) || undefined })} /></label>
                <label>Months in current employment<input type="number" value={form.employment_months} onChange={(event) => setForm({ ...form, employment_months: Number(event.target.value) })} /></label>
              </div>
              <button className="primary-link" type="submit">Create application</button>
            </form>
          </article>

          <article className="panel-card agent-panel operations-only">
            <h2>Live agent workflow</h2>
            {report?.agent_events?.length ? (
              <ol className="agent-timeline">
                {report.agent_events.map((agent) => (
                  <li key={`${agent.event_type}-${agent.created_at}`}><strong>{agent.event_type.replace('agent.', '').replace('.completed', '').replaceAll('_', ' ')}</strong><span>Complete</span></li>
                ))}
              </ol>
            ) : <p>Submit an application to view the user-scoped agent trace.</p>}
            <p className="agent-note">ML owns risk and fraud scoring. Ollama only produces the applicant-safe explanation.</p>
          </article>

          <article className="panel-card workspace-only">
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
          <article className="feature-card workspace-only">
            <h2>Recent applications</h2>
            <ul>
              {applications.length === 0 ? <li>No applications yet.</li> : applications.map((application) => (
                <li key={application.id}><button className={selectedApplicationId === application.id ? 'application-item selected' : 'application-item'} onClick={() => loadReport(application.id)}>{application.product_type} • ${application.requested_amount} <small>{new Date(application.created_at).toLocaleDateString()}</small></button></li>
              ))}
            </ul>
          </article>
          <article className="feature-card operations-only">
            <h2>Live record log</h2>
            <ul>{events.length === 0 ? <li>No activity recorded yet.</li> : events.slice(0, 6).map((item) => <li key={item.id}><strong>{item.event_type}</strong><br /><small>{new Date(item.created_at).toLocaleString()}</small></li>)}</ul>
          </article>
          <article className="feature-card workspace-only">
            <h2>Recent consents</h2>
            <ul>
              {consents.length === 0 ? <li>No consents yet.</li> : consents.map((consent) => (
                <li key={consent.id}>{consent.consent_type} • {consent.granted ? 'Granted' : 'Denied'}</li>
              ))}
            </ul>
          </article>
          <article className="feature-card operations-only">
            <h2>Enterprise foundation</h2>
            <p>FastAPI, SQLAlchemy, PostgreSQL, Docker, and React form the scalable core.</p>
          </article>
        </div>
      </section>
    </main>
  )
}

export default App
