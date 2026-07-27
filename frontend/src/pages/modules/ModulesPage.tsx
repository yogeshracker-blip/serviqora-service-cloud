import { useQuery } from '@tanstack/react-query'
import { getModules } from '@/api/serviceCloud'
import Loading from '@/components/common/Loading'

const moduleMarks: Record<string, string> = { request: 'R', incident: 'I', change: 'C', assets: 'A', automate: 'Au', ai: 'AI', knowledge: 'K', status: 'S' }
const statusText = { available: 'Available now', foundation: 'Foundation included', roadmap: 'Product roadmap' }

export default function ModulesPage() {
  const modules = useQuery({ queryKey: ['modules'], queryFn: getModules })
  if (modules.isLoading) return <Loading />
  return (
    <div className="space-y-7">
      <div className="page-heading"><div><p className="eyebrow">Platform portfolio</p><h1>Serviqora modules</h1><p>A unified product family for service management, operations, automation, and intelligence.</p></div></div>
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        {modules.data?.map((module) => (
          <article className="card relative overflow-hidden" key={module.slug}>
            <div className="absolute right-0 top-0 h-24 w-24 rounded-bl-full bg-gradient-to-bl from-primary-50 to-transparent" />
            <div className="relative grid h-12 w-12 place-items-center rounded-2xl bg-slate-950 text-sm font-black text-white">{moduleMarks[module.slug]}</div>
            <h2 className="relative mt-5 text-lg font-semibold text-slate-950">{module.name}</h2>
            <p className="relative mt-2 min-h-20 text-sm leading-6 text-slate-500">{module.description}</p>
            <span className={`relative mt-5 inline-flex badge ${module.status === 'available' ? 'bg-emerald-50 text-emerald-700' : module.status === 'foundation' ? 'bg-cyan-50 text-cyan-700' : 'bg-slate-100 text-slate-600'}`}>{statusText[module.status]}</span>
          </article>
        ))}
      </div>
      <section className="card bg-slate-950 text-white"><p className="eyebrow text-cyan-300">Architecture principle</p><h2 className="mt-3 text-2xl font-bold">Modular monolith first. Service extraction when justified.</h2><p className="mt-3 max-w-3xl text-sm leading-6 text-slate-300">The repository establishes shared identity, tenant isolation, audit, service projects, and request workflows before introducing independently deployable incident, change, asset, automation, AI, knowledge, or status services.</p></section>
    </div>
  )
}
