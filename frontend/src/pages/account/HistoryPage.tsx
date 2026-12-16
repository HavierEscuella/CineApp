import { Link } from "react-router-dom";

import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useClearHistory, useHistory } from "../../queries/catalog";
import { formatDateTime, percent } from "../../utils/format";
import { formatClock } from "../../utils/media";

export function HistoryPage() {
  const query = useHistory();
  const clear = useClearHistory();
  return (
    <div className="stack">
      <PageHeader title="Історія перегляду" />
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="Ви ще нічого не переглядали."
      >
        {(items) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Назва</th>
                  <th>Прогрес</th>
                  <th>Востаннє</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.media.id}>
                    <td>
                      <Link to={`/media/${item.media.id}`}>{item.media.title}</Link>
                      {item.episode_title && <span className="muted"> · {item.episode_title}</span>}
                    </td>
                    <td>
                      {item.completed
                        ? "Переглянуто"
                        : `${formatClock(item.position_sec)} (${percent(item.position_sec, item.duration_sec)}%)`}
                    </td>
                    <td>{formatDateTime(item.updated_at)}</td>
                    <td>
                      <button
                        type="button"
                        className="link-button"
                        disabled={clear.isPending}
                        onClick={() => clear.mutate(item.media.id)}
                      >
                        Видалити
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </QueryState>
    </div>
  );
}
