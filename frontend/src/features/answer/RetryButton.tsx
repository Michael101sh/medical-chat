type Props = { label?: string; disabled: boolean; onClick: () => void }

export function RetryButton({ label = 'Try again', disabled, onClick }: Props) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className="border-line bg-surface text-stain mt-2 rounded-md border px-3 py-1.5 text-sm font-medium disabled:opacity-50"
    >
      {label}
    </button>
  )
}
