export type HealthStatus = {
  status: string
  service: string
}

export type ApplicationPayload = {
  product_type: string
  requested_amount: number
  loan_term_months: number
  purpose: string
  monthly_income: number
  existing_monthly_debt: number
  credit_score?: number
  employment_months: number
  email_age_months: number
  device_consistency: number
  professional_score: number
}

export type ApplicationRecord = {
  id: string
  user_id: string
  product_type: string
  requested_amount: number
  loan_term_months: number
  purpose: string
  status: string
  created_at: string
  updated_at: string
}

export type ConsentPayload = {
  consent_type: string
  granted: boolean
  purpose: string
}

export type ConsentRecord = {
  id: string
  user_id: string
  consent_type: string
  granted: boolean
  purpose: string
  created_at: string
}

export type DashboardSummary = {
  applications_total: number
  approved_count: number
}

export type UnderwritingReport = {
  id: string
  user_id: string
  product_type: string
  requested_amount: number
  loan_term_months: number
  purpose: string
  status: string
  created_at: string
  updated_at: string
  decision: string
  score: number
  reason: string
  explanation_summary: string
  explanation_details: string
  risk_score: number
  fraud_score: number
  alternative_trust_score: number
  risk_band: string
  fraud_reasons: string[]
  contributing_factors: string[]
  model_version: string
  narrative_source: string
  agent_events: AgentEvent[]
}

export type StorageSummary = {
  audit_events: number
  encrypted_records: number
}

export type FlowStatus = {
  status: 'operational' | 'unavailable'
  detail: string
}

export type SystemStatus = Record<'database' | 'encryption' | 'ml' | 'agents' | 'ollama', FlowStatus>

export type AgentEvent = {
  event_type: string
  details: Record<string, unknown>
  created_at: string
}

export type AuditEvent = {
  id: string
  application_id: string | null
  event_type: string
  details: string
  created_at: string
}
