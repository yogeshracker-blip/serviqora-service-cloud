import { Navigate, Outlet } from 'react-router-dom'
import Brand from '@/components/common/Brand'
import Loading from '@/components/common/Loading'
import { useAppSelector } from '@/hooks/useAppSelector'

export default function PublicLayout() {
  const { isAuthenticated, loading } = useAppSelector((state) => state.auth)
  if (loading) return <Loading />
  if (isAuthenticated) return <Navigate to="/" replace />
  return (
    <div className="min-h-screen bg-slate-950 px-4 py-10 md:py-16">
      <div className="mx-auto grid max-w-6xl overflow-hidden rounded-3xl bg-white shadow-2xl lg:grid-cols-[1.05fr_0.95fr]">
        <section className="hidden bg-gradient-to-br from-primary-950 via-slate-950 to-cyan-950 p-12 text-white lg:flex lg:flex-col lg:justify-between">
          <Brand inverse />
          <div><p className="eyebrow text-cyan-300">Enterprise service management</p><h2 className="mt-4 text-4xl font-bold leading-tight">Make every request, incident, and operational workflow visible.</h2><p className="mt-5 max-w-lg text-sm leading-7 text-slate-300">Serviqora Service Cloud connects people, services, automation, assets, knowledge, and AI in one governed operating platform.</p></div>
          <p className="text-xs text-slate-500">serviqora.com · Service + Core + Intelligence</p>
        </section>
        <section className="p-7 sm:p-10 lg:p-12"><div className="mb-10 lg:hidden"><Brand /></div><Outlet /></section>
      </div>
    </div>
  )
}
