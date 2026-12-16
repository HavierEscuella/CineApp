import { errorText } from "../utils/errors";

interface Props {
  error: unknown;
  onRetry?: () => void;
}

export function ErrorMessage({ error, onRetry }: Props) {
  return (
    <div className={`alert alert--error${onRetry ? " alert--action" : ""}`} role="alert">
      <span>{errorText(error)}</span>
      {onRetry && (
        <button type="button" className="btn btn--ghost" onClick={onRetry}>
          Спробувати ще
        </button>
      )}
    </div>
  );
}
