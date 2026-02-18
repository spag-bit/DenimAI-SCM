import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { UsersService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import PendingUsers from "@/components/Pending/PendingUsers"
import AddAdminUser from "@/features/admin/components/AddAdminUser"
import {
  type AdminUserTableData,
  columns,
} from "@/features/admin/components/columns"
import { useAdminUsers } from "@/features/admin/hooks/useAdminUsers"
import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/admin")({
  component: Admin,
  beforeLoad: async () => {
    const user = await UsersService.readUserMe()
    // Allow superusers and users with Admin role
    if (!user.is_superuser && user.role_name !== "Admin") {
      throw redirect({ to: "/" })
    }
  },
  head: () => ({
    meta: [{ title: "User Management - Denim AI SCM" }],
  }),
})

function UsersTableContent() {
  const { user: currentUser } = useAuth()
  const { data, isLoading } = useAdminUsers()

  if (isLoading || !data) {
    return <PendingUsers />
  }

  const tableData: AdminUserTableData[] = data.items.map((user) => ({
    ...user,
    isCurrentUser: currentUser?.id === user.id,
  }))

  return <DataTable columns={columns} data={tableData} />
}

function UsersTable() {
  return (
    <Suspense fallback={<PendingUsers />}>
      <UsersTableContent />
    </Suspense>
  )
}

function Admin() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            User Management
          </h1>
          <p className="text-muted-foreground">
            Create, edit, and manage user accounts for your organization
          </p>
        </div>
        <AddAdminUser />
      </div>
      <UsersTable />
    </div>
  )
}
