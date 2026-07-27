import axios, { type AxiosInstance, type InternalAxiosRequestConfig } from 'axios'
import { store } from '@/store'
import { clearCredentials, setSession } from '@/store/slices/authSlice'
import type { SessionResponse } from '@/types'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = store.getState().auth.accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

let isRefreshing = false
let refreshQueue: Array<(token: string) => void> = []

function resolveQueue(token: string) {
  refreshQueue.forEach((resolve) => resolve(token))
  refreshQueue = []
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config as InternalAxiosRequestConfig & { _retried?: boolean }
    const authEndpoint = original.url?.includes('/auth/login')
      || original.url?.includes('/auth/register')
      || original.url?.includes('/auth/refresh')

    if (error.response?.status !== 401 || original._retried || authEndpoint) {
      return Promise.reject(error)
    }

    if (isRefreshing) {
      return new Promise((resolve) => {
        refreshQueue.push((token) => {
          original.headers.Authorization = `Bearer ${token}`
          resolve(apiClient(original))
        })
      })
    }

    original._retried = true
    isRefreshing = true
    try {
      const { data } = await axios.post<SessionResponse>(
        `${BASE_URL}/api/v1/auth/refresh`,
        {},
        { withCredentials: true },
      )
      store.dispatch(setSession(data))
      resolveQueue(data.access_token)
      original.headers.Authorization = `Bearer ${data.access_token}`
      return apiClient(original)
    } catch {
      refreshQueue = []
      store.dispatch(clearCredentials())
      return Promise.reject(error)
    } finally {
      isRefreshing = false
    }
  },
)

export { BASE_URL }
export default apiClient
