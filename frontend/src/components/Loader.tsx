export function Loader({ label = "Завантаження…" }: { label?: string }) {
  return (
    <div className="loader" role="status" aria-live="polite">
      <span className="loader__spinner" aria-hidden="true" />
      {label}
    </div>
  );
}
