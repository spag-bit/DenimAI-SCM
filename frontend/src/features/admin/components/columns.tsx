import type { ColumnDef } from "@tanstack/react-table"

import type { AdminUserPublic } from "@/features/admin/api"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"

import { UserActionsMenu } from "./UserActionsMenu"

export type AdminUserTableData = AdminUserPublic & {
  isCurrentUser: boolean
}

export const columns: ColumnDef<AdminUserTableData>[] = [
  {
    accessorKey: "fullName",
    header: "Full Name",
    cell: ({ row }) => {
      const fullName = row.original.fullName
      return (
        <div className="flex items-center gap-2">
          <span
            className={cn("font-medium", !fullName && "text-muted-foreground")}
          >
            {fullName || "N/A"}
          </span>
          {row.original.isCurrentUser && (
            <Badge variant="outline" className="text-xs">
              You
            </Badge>
          )}
        </div>
      )
    },
  },
  {
    accessorKey: "email",
    header: "Email",
    cell: ({ row }) => (
      <span className="text-muted-foreground">{row.original.email}</span>
    ),
  },
  {
    accessorKey: "roleName",
    header: "Role",
    cell: ({ row }) => (
      <Badge variant="secondary">{row.original.roleName || "No role"}</Badge>
    ),
  },
  {
    accessorKey: "factoryNames",
    header: "Factories",
    cell: ({ row }) => {
      const factories = row.original.factoryNames
      if (!factories || factories.length === 0) {
        return <span className="text-muted-foreground">None</span>
      }
      return (
        <div className="flex flex-wrap gap-1">
          {factories.map((name) => (
            <Badge key={name} variant="outline" className="text-xs">
              {name}
            </Badge>
          ))}
        </div>
      )
    },
  },
  {
    accessorKey: "isActive",
    header: "Status",
    cell: ({ row }) => (
      <div className="flex items-center gap-2">
        <span
          className={cn(
            "size-2 rounded-full",
            row.original.isActive ? "bg-green-500" : "bg-gray-400",
          )}
        />
        <span className={row.original.isActive ? "" : "text-muted-foreground"}>
          {row.original.isActive ? "Active" : "Inactive"}
        </span>
      </div>
    ),
  },
  {
    id: "actions",
    header: () => <span className="sr-only">Actions</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <UserActionsMenu
          user={row.original}
          isCurrentUser={row.original.isCurrentUser}
        />
      </div>
    ),
  },
]
