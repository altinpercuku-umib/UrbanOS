
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Building2,
  Users,
  UserRound,
  CalendarDays,
  FileText,
  FolderKanban,
  Settings,
  ChevronDown,
  PanelLeftClose,
} from "lucide-react";

const sections = [
  {
    title: "WORKSPACE",
    links: [
      { name: "Overview", path: "/", icon: LayoutDashboard },
      { name: "Businesses", path: "/businesses", icon: Building2 },
      { name: "Leads", path: "/leads", icon: Users },
      { name: "Contacts", path: "/contacts", icon: UserRound },
    ],
  },
  {
    title: "MANAGEMENT",
    links: [
      { name: "Activities", path: "/activities", icon: CalendarDays },
      { name: "Grant applications", path: "/grants", icon: FileText },
      { name: "Projects", path: "/projects", icon: FolderKanban },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="flex h-screen w-[248px] shrink-0 flex-col border-r border-[#e8e8e5] bg-white">
      <div className="flex h-[68px] items-center justify-between border-b border-[#eeeeeb] px-5">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 items-center justify-center bg-[#263b59] text-sm font-bold text-white">
            U
          </div>
          <div>
            <p className="text-[15px] font-semibold tracking-tight">UrbanOS</p>
            <p className="text-[10px] text-[#92969d]">BUSINESS PLATFORM</p>
          </div>
        </div>
        <PanelLeftClose size={17} className="text-[#a1a4aa]" />
      </div>

      <button className="mx-3 mt-5 flex items-center justify-between border border-[#e9e9e6] px-3 py-2.5 text-left hover:bg-[#fafaf9]">
        <div>
          <p className="text-xs font-medium">Urban Advertising</p>
          <p className="mt-0.5 text-[11px] text-[#92969d]">Workspace</p>
        </div>
        <ChevronDown size={15} className="text-[#92969d]" />
      </button>

      <nav className="flex-1 space-y-7 px-3 pt-8">
        {sections.map((section) => (
          <div key={section.title}>
            <p className="mb-2 px-3 text-[10px] font-semibold tracking-[0.12em] text-[#a0a3a8]">
              {section.title}
            </p>

            <div className="space-y-0.5">
              {section.links.map(({ name, path, icon: Icon }) => (
                <NavLink
                  key={path}
                  to={path}
                  end={path === "/"}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2 text-[13px] transition-colors ${
                      isActive
                        ? "bg-[#f0f3f7] font-semibold text-[#263b59]"
                        : "text-[#626872] hover:bg-[#f7f7f5] hover:text-[#20252d]"
                    }`
                  }
                >
                  <Icon size={16} strokeWidth={1.8} />
                  {name}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-[#eeeeeb] p-3">
        <button className="flex w-full items-center gap-3 px-3 py-2 text-[13px] text-[#626872] hover:bg-[#f7f7f5]">
          <Settings size={16} />
          Settings
        </button>

        <div className="mt-3 flex items-center gap-3 px-3 py-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[#e9edf2] text-xs font-semibold text-[#34465e]">
            A
          </div>
          <div>
            <p className="text-xs font-semibold">Administrator</p>
            <p className="text-[11px] text-[#92969d]">Account settings</p>
          </div>
        </div>
      </div>
    </aside>
  );
}
