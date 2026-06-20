import { createContext, useCallback, useContext, useEffect, useState, ReactNode } from 'react'
import { api, User } from '../api/client'

interface AuthContextValue {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (data: { email: string; password: string; full_name: string; department_id?: string }) => Promise<void>
  logout: () => Promise<void>
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    try {
      const u = await api.me()
      setUser(u)
    } catch {
      setUser(null)
      api.setToken(null)
    }
  }, [])

  useEffect(() => {
    const token = api.getToken()
    if (token) {
      refreshUser().finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [refreshUser])

  const login = async (email: string, password: string) => {
    const data = await api.login(email, password)
    api.setToken(data.access)
    setUser(data.user)
  }

  const register = async (payload: { email: string; password: string; full_name: string; department_id?: string }) => {
    const data = await api.register(payload)
    api.setToken(data.access)
    setUser(data.user)
  }

  const logout = async () => {
    try {
      await api.logout()
    } finally {
      api.setToken(null)
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
