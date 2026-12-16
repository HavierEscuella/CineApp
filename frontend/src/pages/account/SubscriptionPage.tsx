import { useState, type FormEvent } from "react";

import type { Plan } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import {
  useMySubscription,
  usePayments,
  usePlans,
  useSubscriptionActions,
} from "../../queries/account";
import { formatDate, formatDateTime } from "../../utils/format";
import { PLAN_LABELS, qualityLabel } from "../../utils/media";

const DEMO_CARD_TOKEN = "tok_visa";

function PlanCard({ plan, current }: { plan: Plan; current: boolean }) {
  return (
    <div className={`card plan${current ? " plan--current" : ""}`}>
      <h2>{plan.title}</h2>
      <strong className="plan__price">
        {plan.price_uah === 0 ? "0 грн" : `${plan.price_uah} грн / ${plan.period_days} днів`}
      </strong>
      <ul className="list">
        <li>Якість до {qualityLabel(plan.max_quality)}</li>
        <li>{plan.has_ads ? "З рекламою" : "Без реклами"}</li>
        <li>
          {plan.allows_premium_content ? "Ексклюзивні фільми та серіали" : "Лише відкритий каталог"}
        </li>
      </ul>
      {current && <span className="badge badge--success">Ваш тариф</span>}
    </div>
  );
}

function BuyForm() {
  const { subscribe } = useSubscriptionActions();
  const [token, setToken] = useState(DEMO_CARD_TOKEN);
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    subscribe.mutate(token);
  };
  return (
    <form className="card stack" onSubmit={handleSubmit}>
      <h2>Оформити Преміум</h2>
      <label className="field">
        Токен картки (пісочниця)
        <input required value={token} onChange={(event) => setToken(event.target.value)} />
      </label>
      <p className="muted">
        Це тестовий платіжний шлюз: токен, що починається з «tok_fail», буде відхилено.
      </p>
      {subscribe.isError && <ErrorMessage error={subscribe.error} />}
      <button type="submit" className="btn btn--primary" disabled={subscribe.isPending}>
        {subscribe.isPending ? "Оплата…" : "Підписатися"}
      </button>
    </form>
  );
}

function Payments() {
  const query = usePayments();
  return (
    <QueryState
      query={query}
      empty={(items) => items.length === 0}
      emptyText="Платежів ще не було."
    >
      {(items) => (
        <div className="card table-wrap">
          <table>
            <thead>
              <tr>
                <th>Дата</th>
                <th>Тариф</th>
                <th>Сума</th>
                <th>Статус</th>
              </tr>
            </thead>
            <tbody>
              {items.map((payment) => (
                <tr key={payment.id}>
                  <td>{formatDateTime(payment.paid_at)}</td>
                  <td>{PLAN_LABELS[payment.plan]}</td>
                  <td>{payment.amount_uah} грн</td>
                  <td>{payment.status === "PAID" ? "Сплачено" : "Відхилено"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </QueryState>
  );
}

export function SubscriptionPage() {
  const mine = useMySubscription();
  const plans = usePlans();
  const { cancel } = useSubscriptionActions();
  return (
    <div className="stack">
      <PageHeader title="Підписка" />
      <QueryState query={plans}>
        {(items) => (
          <QueryState query={mine}>
            {(state) => (
              <>
                <div className="grid">
                  {items.map((plan) => (
                    <PlanCard key={plan.type} plan={plan} current={plan.type === state.plan.type} />
                  ))}
                </div>
                {state.subscription ? (
                  <div className="card row">
                    <span>
                      Преміум діє до <strong>{formatDate(state.subscription.expires_at)}</strong>
                      {state.subscription.status === "CANCELLED" && " (поновлення скасовано)"}
                    </span>
                    {state.subscription.status === "ACTIVE" && (
                      <button
                        type="button"
                        className="btn btn--danger"
                        disabled={cancel.isPending}
                        onClick={() => cancel.mutate()}
                      >
                        Скасувати підписку
                      </button>
                    )}
                  </div>
                ) : (
                  <BuyForm />
                )}
              </>
            )}
          </QueryState>
        )}
      </QueryState>
      {cancel.isError && <ErrorMessage error={cancel.error} />}
      <h2>Платежі</h2>
      <Payments />
    </div>
  );
}
