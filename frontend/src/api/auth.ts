import apiClient from './client'
import type { SessionResponse } from '@/types'

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  full_name: string
  email: string
  password: string
  company_name: string
  job_title?: string
}

export async function loginUser(data: LoginRequest): Promise<SessionResponse> {
  return (await apiClient.post<SessionResponse>('/api/v1/auth/login', data)).data
}

export async function registerUser(data: RegisterRequest): Promise<SessionResponse> {
  return (await apiClient.post<SessionResponse>('/api/v1/auth/register', data)).data
}
