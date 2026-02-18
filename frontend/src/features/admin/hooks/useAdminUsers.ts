import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"

import {
  type AdminUserCreate,
  type AdminUserUpdate,
  createAdminUser,
  deactivateAdminUser,
  fetchAdminUsers,
  fetchFactories,
  fetchRoles,
  updateAdminUser,
} from "../api"

export const ADMIN_USERS_KEY = ["admin-users"]
export const ROLES_KEY = ["roles"]
export const FACTORIES_KEY = ["factories"]

export function useAdminUsers(page = 1, limit = 20) {
  return useQuery({
    queryKey: [...ADMIN_USERS_KEY, page, limit],
    queryFn: () => fetchAdminUsers(page, limit),
  })
}

export function useRoles() {
  return useQuery({
    queryKey: ROLES_KEY,
    queryFn: fetchRoles,
    staleTime: 5 * 60 * 1000,
  })
}

export function useFactories() {
  return useQuery({
    queryKey: FACTORIES_KEY,
    queryFn: fetchFactories,
    staleTime: 5 * 60 * 1000,
  })
}

export function useCreateAdminUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: AdminUserCreate) => createAdminUser(data),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ADMIN_USERS_KEY })
    },
  })
}

export function useUpdateAdminUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ userId, data }: { userId: string; data: AdminUserUpdate }) =>
      updateAdminUser(userId, data),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ADMIN_USERS_KEY })
    },
  })
}

export function useDeactivateAdminUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (userId: string) => deactivateAdminUser(userId),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ADMIN_USERS_KEY })
    },
  })
}
