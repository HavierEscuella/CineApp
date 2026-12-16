interface Props {
  total: number;
  limit: number;
  offset: number;
  onChange: (offset: number) => void;
}

export function Pagination({ total, limit, offset, onChange }: Props) {
  const pages = Math.max(1, Math.ceil(total / limit));
  const current = Math.floor(offset / limit) + 1;
  if (pages === 1) return null;
  return (
    <div className="row pager">
      <button
        type="button"
        className="btn btn--ghost"
        disabled={current === 1}
        onClick={() => onChange(offset - limit)}
      >
        Назад
      </button>
      <span className="muted">
        Сторінка {current} з {pages}
      </span>
      <button
        type="button"
        className="btn btn--ghost"
        disabled={current === pages}
        onClick={() => onChange(offset + limit)}
      >
        Далі
      </button>
    </div>
  );
}
