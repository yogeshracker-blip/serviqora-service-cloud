import { useEffect } from 'react'
import axios from 'axios'
import { RouterProvider } from 'react-router-dom'
import { BASE_URL } from '@/api/client'
import { useAppDispatch } from '@/hooks/useAppDispatch'
import { router } from '@/router'
import { clearCredentials, setSession } from '@/store/slices/authSlice'
import type { SessionResponse } from '@/types'

function SessionRestore() {
  const dispatch = useAppDispatch()
  useEffect(() => {
    async function restore() {
      try {
        const { data } = await axios.post<SessionResponse>(`${BASE_URL}/api/v1/auth/refresh`, {}, { withCredentials: true })
        dispatch(setSession(data))
      } catch {
        dispatch(clearCredentials())
      }
    }
    void restore()
  }, [dispatch])
  return null
}

export default function App() {
  return <><SessionRestore /><RouterProvider router={router} /></>
}
