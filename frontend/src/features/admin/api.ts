import { OpenAPI } from "@/client/core/OpenAPI"

function getHeaders(): HeadersInit {
  const token = localStorage.getItem("access_token")
  return {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }
}

function baseUrl(): string {
  return OpenAPI.BASE || ""
}

// ---------------------------------------------------------------------------
// Types (matching backend camelCase output)
// ---------------------------------------------------------------------------

export interface AdminUserPublic {
  id: string
  email: string
  isActive: boolean
  isSuperuser: boolean
  fullName: string | null
  createdAt: string | null
  tenantId: string
  roleId: string | null
  roleName: string | null
  factoryIds: string[]
  factoryNames: string[]
}

export interface AdminUsersPage {
  items: AdminUserPublic[]
  total: number
  page: number
  limit: number
}

export interface AdminUserCreate {
  email: string
  fullName: string
  password: string
  roleId: string
  factoryIds: string[]
}

export interface AdminUserUpdate {
  fullName?: string
  roleId?: string
  factoryIds?: string[]
  isActive?: boolean
}

export interface RolePublic {
  id: string
  name: string
  description: string | null
  tenantId: string
}

export interface FactoryPublic {
  id: string
  name: string
  status: string
  tenantId: string
}

// ---------------------------------------------------------------------------
// Admin User CRUD
// ---------------------------------------------------------------------------

export async function fetchAdminUsers(
  page = 1,
  limit = 20,
): Promise<AdminUsersPage> {
  const res = await fetch(
    `${baseUrl()}/api/v1/admin/users/?page=${page}&limit=${limit}`,
    { headers: getHeaders() },
  )
  if (!res.ok) throw new Error("Failed to fetch users")
  return res.json()
}

export async function createAdminUser(
  data: AdminUserCreate,
): Promise<AdminUserPublic> {
  const res = await fetch(`${baseUrl()}/api/v1/admin/users/`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || "Failed to create user")
  }
  return res.json()
}

export async function updateAdminUser(
  userId: string,
  data: AdminUserUpdate,
): Promise<AdminUserPublic> {
  const res = await fetch(`${baseUrl()}/api/v1/admin/users/${userId}`, {
    method: "PUT",
    headers: getHeaders(),
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || "Failed to update user")
  }
  return res.json()
}

export async function deactivateAdminUser(userId: string): Promise<void> {
  const res = await fetch(`${baseUrl()}/api/v1/admin/users/${userId}`, {
    method: "DELETE",
    headers: getHeaders(),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || "Failed to deactivate user")
  }
}

// ---------------------------------------------------------------------------
// Roles & Factories (existing endpoints, for dropdown selection)
// ---------------------------------------------------------------------------

export async function fetchRoles(): Promise<RolePublic[]> {
  const res = await fetch(`${baseUrl()}/api/v1/roles/`, {
    headers: getHeaders(),
  })
  if (!res.ok) throw new Error("Failed to fetch roles")
  const data = await res.json()
  return data.data ?? data
}

export async function fetchFactories(): Promise<FactoryPublic[]> {
  const res = await fetch(`${baseUrl()}/api/v1/factories/`, {
    headers: getHeaders(),
  })
  if (!res.ok) throw new Error("Failed to fetch factories")
  const data = await res.json()
  return data.data ?? data
}
