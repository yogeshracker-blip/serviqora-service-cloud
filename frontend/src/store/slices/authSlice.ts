import { createSlice, type PayloadAction } from '@reduxjs/toolkit'
import type { Membership, SessionResponse, User } from '@/types'

interface AuthState {
  user: User | null
  memberships: Membership[]
  accessToken: string | null
  isAuthenticated: boolean
  loading: boolean
}

const initialState: AuthState = {
  user: null,
  memberships: [],
  accessToken: null,
  isAuthenticated: false,
  loading: true,
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setSession: (state, action: PayloadAction<SessionResponse>) => {
      state.user = action.payload.user
      state.memberships = action.payload.memberships
      state.accessToken = action.payload.access_token
      state.isAuthenticated = true
      state.loading = false
    },
    clearCredentials: (state) => {
      state.user = null
      state.memberships = []
      state.accessToken = null
      state.isAuthenticated = false
      state.loading = false
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
  },
})

export const { setSession, clearCredentials, setLoading } = authSlice.actions
export default authSlice.reducer
