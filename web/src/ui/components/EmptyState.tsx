import type { ReactNode } from 'react'

interface EmptyStateProps {
  title: string
  children: ReactNode
}

export function EmptyState({ title, children }: EmptyStateProps) {
  return (
    <div className="rounded-xl border border-dashed border-line p-6 text-center">
      <p className="text-sm font-semibold text-ink">{title}</p>
      <div className="mt-1 text-sm text-muted">{children}</div>
    </div>
  )
}
