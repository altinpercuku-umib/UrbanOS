
import {
  Search,
  Plus,
  ArrowUpRight,
  ArrowRight,
  MoreHorizontal,
  Building2,
  Users,
  BriefcaseBusiness,
  FileText,
  Clock3,
} from "lucide-react";

const metrics = [
  { label: "Total businesses", value: "—", note: "Business records", icon: Building2 },
  { label: "Open leads", value: "—", note: "Active opportunities", icon: Users },
  { label: "Active projects", value: "—", note: "Ongoing work", icon: BriefcaseBusiness },
  { label: "Grant applications", value: "—", note: "Applications tracked", icon: FileText },
];

const projects = [
  { name: "Website redesign", business: "Example Business", owner: "AS", status: "In progress", date: "Dec 30, 2026" },
  { name: "Digital marketing campaign", business: "Sample Company", owner: "BK", status: "Planned", date: "Jan 05, 2027" },
  { name: "Grant application support", business: "Demo Enterprise", owner: "AS", status: "On hold", date: "Jan 12, 2027" },
];

const activities = [
  { title: "Follow up with a client", type: "Call", time: "Today" },
  { title: "Review project requirements", type: "Task", time: "Tomorrow" },
  { title: "Prepare grant documentation", type: "Task", time: "Jan 02" },
];

function Status({ status }) {
  const styles = {
    "In progress": "bg-blue-50 text-blue-700",
    Planned: "bg-[#f1f1ef] text-[#626872]",
    "On hold": "bg-amber-50 text-amber-700",
  };

  return (
    <span className={`inline-flex px-2 py-1 text-[11px] font-medium ${styles[status]}`}>
      {status}
    </span>
  );
}

export default function Dashboard() {
  return (
    <div className="mx-auto max-w-[1500px]">
      <header className="mb-8 flex flex-wrap items-center justify-between gap-4 border-b border-[#e8e8e5] pb-5">
        <div>
          <p className="mb-1 text-xs text-[#92969d]">Workspace / Overview</p>
          <h1 className="text-[25px] font-semibold tracking-tight text-[#20252d]">
            Overview
          </h1>
          <p className="mt-1 text-[13px] text-[#858a92]">
            A summary of your business operations.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button className="flex h-9 items-center gap-2 border border-[#e5e5e1] bg-white px-3 text-xs text-[#626872] hover:bg-[#fafaf9]">
            <Search size={14} />
            Search
            <span className="ml-3 text-[#a0a3a8]">Ctrl K</span>
          </button>
          <button className="flex h-9 items-center gap-2 bg-[#263b59] px-3 text-xs font-medium text-white hover:bg-[#1e304a]">
            <Plus size={15} />
            Create new
          </button>
        </div>
      </header>

      <section className="mb-9">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-sm font-semibold">Business overview</h2>
          <span className="text-[11px] text-[#92969d]">All records</span>
        </div>

        <div className="grid grid-cols-2 border border-[#e8e8e5] bg-white xl:grid-cols-4">
          {metrics.map((metric, index) => {
            const Icon = metric.icon;
            return (
              <div
                key={metric.label}
                className={`p-5 ${index !== 0 ? "border-l border-[#eeeeeb]" : ""}`}
              >
                <div className="flex items-center justify-between">
                  <p className="text-xs text-[#777d86]">{metric.label}</p>
                  <Icon size={16} strokeWidth={1.7} className="text-[#8b929c]" />
                </div>
                <p className="mt-5 text-[27px] font-semibold tracking-tight">
                  {metric.value}
                </p>
                <p className="mt-1 text-[11px] text-[#a0a3a8]">{metric.note}</p>
              </div>
            );
          })}
        </div>
      </section>

      <div className="grid gap-8 xl:grid-cols-[1.65fr_1fr]">
        <section className="min-w-0">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold">Recent projects</h2>
              <p className="mt-1 text-xs text-[#92969d]">
                Keep track of ongoing work.
              </p>
            </div>
            <button className="flex items-center gap-1 text-xs font-medium text-[#526986] hover:text-[#263b59]">
              View all <ArrowRight size={14} />
            </button>
          </div>

          <div className="overflow-x-auto border border-[#e8e8e5] bg-white">
            <table className="w-full min-w-[580px] text-left">
              <thead>
                <tr className="border-b border-[#eeeeeb] bg-[#fafaf9]">
                  {["PROJECT", "BUSINESS", "OWNER", "STATUS", "DUE DATE"].map((heading) => (
                    <th key={heading} className="px-4 py-3 text-[10px] font-semibold tracking-wide text-[#92969d]">
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {projects.map((project) => (
                  <tr key={project.name} className="border-b border-[#eeeeeb] last:border-0 hover:bg-[#fcfcfb]">
                    <td className="px-4 py-4 text-xs font-medium text-[#303640]">{project.name}</td>
                    <td className="px-4 py-4 text-xs text-[#777d86]">{project.business}</td>
                    <td className="px-4 py-4">
                      <span className="flex h-7 w-7 items-center justify-center rounded-full bg-[#edf0f3] text-[10px] font-semibold text-[#46566b]">
                        {project.owner}
                      </span>
                    </td>
                    <td className="px-4 py-4"><Status status={project.status} /></td>
                    <td className="px-4 py-4 text-xs text-[#777d86]">{project.date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="border-t border-[#eeeeeb] px-4 py-3 text-[10px] text-[#a0a3a8]">
              Illustrative preview data — API connection coming next.
            </p>
          </div>
        </section>

        <section>
          <div className="mb-4">
            <h2 className="text-sm font-semibold">Upcoming activities</h2>
            <p className="mt-1 text-xs text-[#92969d]">
              Tasks that need your attention.
            </p>
          </div>

          <div className="border border-[#e8e8e5] bg-white">
            {activities.map((activity, index) => (
              <div key={activity.title} className="flex items-start gap-3 border-b border-[#eeeeeb] p-4 last:border-0">
                <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center bg-[#f3f4f4] text-[#697582]">
                  <Clock3 size={15} />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-medium text-[#303640]">{activity.title}</p>
                  <p className="mt-1 text-[11px] text-[#92969d]">{activity.type} · {activity.time}</p>
                </div>
                <MoreHorizontal size={16} className="text-[#a0a3a8]" />
              </div>
            ))}
            <button className="flex w-full items-center justify-between border-t border-[#eeeeeb] px-4 py-3 text-xs font-medium text-[#526986] hover:bg-[#fafaf9]">
              View activity list <ArrowUpRight size={14} />
            </button>
          </div>
        </section>
      </div>
    </div>
  );
}
