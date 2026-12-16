import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useAdminSubscriptions, useRunExpiryJob } from "../../queries/admin";
import { formatDate } from "../../utils/format";
import { PLAN_LABELS } from "../../utils/media";

const STATUS_LABELS = { ACTIVE: "Активна", CANCELLED: "Скасована", EXPIRED: "Завершена" } as const;

export function SubscriptionsAdminPage() {
  const query = useAdminSubscriptions();
  const job = useRunExpiryJob();
  return (
    <div className="stack">
      <PageHeader
        title="Підписки"
        actions={
          <button
            type="button"
            className="btn btn--ghost"
            disabled={job.isPending}
            onClick={() => job.mutate()}
          >
            Перевірити терміни дії
          </button>
        }
      />
      {job.isSuccess && (
        <p className="alert alert--success">
          Попереджень надіслано: {job.data.warned}, завершено підписок: {job.data.expired}
        </p>
      )}
      {job.isError && <ErrorMessage error={job.error} />}
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="Підписок ще немає."
      >
        {(items) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>№</th>
                  <th>Тариф</th>
                  <th>Статус</th>
                  <th>Початок</th>
                  <th>Діє до</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>{PLAN_LABELS[item.plan]}</td>
                    <td>{STATUS_LABELS[item.status]}</td>
                    <td>{formatDate(item.started_at)}</td>
                    <td>{formatDate(item.expires_at)}</td>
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
