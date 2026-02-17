import { useQuery } from "@tanstack/react-query"
import { isLoggedIn } from "./useAuth"

interface PermissionsResponse {
  permissions: string[]
}

/**
 * Hook to fetch the current user's module permissions.
 * Returns list of module names the user can access based on their role.
 */
const usePermissions = () => {
  const { data, isLoading, error } = useQuery<string[], Error>({
    queryKey: ["user permissions"],
    queryFn: async () => {
      const token = localStorage.getItem("access_token")
      const response = await fetch("/api/v1/users/me/permissions", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error("Failed to fetch permissions")
      }

      const data: PermissionsResponse = await response.json()
      return data.permissions
    },
    enabled: isLoggedIn(),
    staleTime: 5 * 60 * 1000, // 5 minutes - permissions don't change frequently
  })

  return {
    permissions: data ?? [],
    isLoading,
    error,
    hasPermission: (moduleName: string) => data?.includes(moduleName) ?? false,
  }
}

export default usePermissions
