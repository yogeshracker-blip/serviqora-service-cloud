export default function Loading({ label = 'Loading Serviqora...' }: { label?: string }) {
  return (
    <div className="flex min-h-56 items-center justify-center gap-3 text-sm font-medium text-slate-500">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-primary-200 border-t-primary-600" />
      {label}
    </div>
  )
}
