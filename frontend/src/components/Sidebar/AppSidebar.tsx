import {
  Bell,
  CheckCircle2,
  Clock,
  Home,
  Palette,
  Users,
} from "lucide-react"

import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
} from "@/components/ui/sidebar"
import useAuth from "@/hooks/useAuth"
import usePermissions from "@/hooks/usePermissions"
import { type Item, Main } from "./Main"
import { User } from "./User"

// Map sidebar items to permission module names
interface ItemWithPermission extends Item {
  permission?: string // Optional permission required to view this item
}

const baseItems: ItemWithPermission[] = [
  { icon: Home, title: "Dashboard", path: "/", permission: "dashboard" },
  { icon: Palette, title: "Color Lab", path: "/items", permission: "color_lab" },
  { icon: CheckCircle2, title: "Quality Control", path: "/items", permission: "quality_control" },
  { icon: Clock, title: "Delay Predictor", path: "/items", permission: "delay_predictor" },
  { icon: Bell, title: "Alerts", path: "/items", permission: "alerts" },
]

export function AppSidebar() {
  const { user: currentUser } = useAuth()
  const { hasPermission } = usePermissions()

  // Filter items based on user permissions
  const filteredItems = baseItems.filter((item) => {
    if (!item.permission) return true // No permission required
    return hasPermission(item.permission)
  })

  // Add Admin item if user is superuser or has Admin role
  const isAdmin =
    currentUser?.is_superuser || currentUser?.role_name === "Admin"
  const items = isAdmin
    ? [...filteredItems, { icon: Users, title: "Admin", path: "/admin" }]
    : filteredItems

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Main items={items} />
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
