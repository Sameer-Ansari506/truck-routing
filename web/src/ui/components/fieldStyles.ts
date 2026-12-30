export const FIELD_CLASSES =
  'h-10 w-full rounded-lg border bg-white px-3 text-sm text-ink placeholder:text-muted/70 focus:outline-2 focus:outline-offset-0 focus:outline-accent'

export function fieldBorder(hasError: boolean): string {
  return hasError ? 'border-red-600' : 'border-line'
}
