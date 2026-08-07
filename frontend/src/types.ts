export type HealthStatus = {
  status: string
  service: string
}

export type ApplicationPayload = {
  product_type: string
  requested_amount: number
  loan_term_months: number
  purpose: string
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
}
