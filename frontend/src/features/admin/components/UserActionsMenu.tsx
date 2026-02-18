import { MoreHorizontal } from "lucide-react"
import { useState } from "react"

import type { AdminUserPublic } from "@/features/admin/api"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

import DeactivateUser from "./DeactivateUser"
import EditAdminUser from "./EditAdminUser"

interface UserActionsMenuProps {
  user: AdminUserPublic
  isCurrentUser: boolean
}

export function UserActionsMenu({ user, isCurrentUser }: UserActionsMenuProps) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <DropdownMenu open={isOpen} onOpenChange={setIsOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" className="size-8">
          <MoreHorizontal className="size-4" />
          <span className="sr-only">Open menu</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <DropdownMenuLabel>Actions</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <EditAdminUser user={user} onSuccess={() => setIsOpen(false)} />
        {!isCurrentUser && user.isActive && (
          <>
            <DropdownMenuSeparator />
            <DeactivateUser
              userId={user.id}
              userName={user.fullName || user.email}
              onSuccess={() => setIsOpen(false)}
            />
          </>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
