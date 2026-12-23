export function Waiting({ children }: { children: string }) {
  return (
    <p className="text-muted flex items-center gap-2 text-sm">
      <span aria-hidden className="bg-stain size-2 animate-pulse rounded-full" />
      {children}
    </p>
  )
}
