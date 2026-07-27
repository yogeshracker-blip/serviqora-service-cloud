export default function Brand({ compact = false, inverse = false }: { compact?: boolean; inverse?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-primary-500 to-cyan-500 text-lg font-black text-white shadow-lg shadow-primary-900/20">
        S
      </div>
      {!compact && (
        <div>
          <div className={`text-lg font-bold tracking-tight ${inverse ? 'text-white' : 'text-slate-950'}`}>Serviqora</div>
          <div className="text-[10px] font-semibold uppercase tracking-[0.22em] text-primary-600">Service Cloud</div>
        </div>
      )}
    </div>
  )
}
