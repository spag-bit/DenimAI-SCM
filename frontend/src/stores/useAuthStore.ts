import { create } from "zustand"
import type { UserPublic } from "@/client"

interface AuthState {
  accessToken: string | null
  refreshToken: string | null
  user: UserPublic | null
  isAuthenticated: boolean
  setTokens: (accessToken: string, refreshToken?: string | null) => void
  setUser: (user: UserPublic | null) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  accessToken: localStorage.getItem("access_token"),
  refreshToken: localStorage.getItem("refresh_token"),
  user: null,
  isAuthenticated: localStorage.getItem("access_token") !== null,

  setTokens: (accessToken: string, refreshToken?: string | null) => {
    localStorage.setItem("access_token", accessToken)
    if (refreshToken) {
      localStorage.setItem("refresh_token", refreshToken)
    }
    set({
      accessToken,
      refreshToken: refreshToken ?? null,
      isAuthenticated: true,
    })
  },

  setUser: (user: UserPublic | null) => {
    set({ user })
  },

  logout: () => {
    localStorage.removeItem("access_token")
    localStorage.removeItem("refresh_token")
    set({
      accessToken: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,
    })
  },
}))
