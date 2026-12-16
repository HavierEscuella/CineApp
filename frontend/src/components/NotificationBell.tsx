import { useEffect, useRef, useState } from "react";

import { useMarkRead, useNotifications } from "../queries/account";
import { formatDateTime } from "../utils/format";
import { Icon } from "./Icon";
import { QueryState } from "./QueryState";

export function NotificationBell() {
  const [open, setOpen] = useState(false);
  const query = useNotifications();
  const markRead = useMarkRead();
  const ref = useRef<HTMLDivElement>(null);
  const unread = query.data?.unread ?? 0;

  useEffect(() => {
    if (!open) return;
    const close = (event: MouseEvent) => {
      if (!ref.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [open]);

  return (
    <div className="bell" ref={ref}>
      <button
        type="button"
        className="icon-button"
        aria-label={`Сповіщення, непрочитаних: ${unread}`}
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        <Icon name="bell" />
        {unread > 0 && <span className="bell__count">{unread}</span>}
      </button>
      {open && (
        <div className="bell__dropdown card" role="dialog" aria-label="Сповіщення">
          <div className="row bell__head">
            <strong>Сповіщення</strong>
            <button
              type="button"
              className="btn btn--ghost"
              disabled={unread === 0 || markRead.isPending}
              onClick={() => markRead.mutate("all")}
            >
              Прочитати всі
            </button>
          </div>
          <QueryState
            query={query}
            empty={(page) => page.items.length === 0}
            emptyText="Сповіщень немає."
          >
            {(page) => (
              <ul className="bell__list">
                {page.items.map((item) => (
                  <li key={item.id} className={item.is_read ? "" : "bell__item--unread"}>
                    <p>{item.message}</p>
                    <div className="row">
                      <span className="muted">{formatDateTime(item.created_at)}</span>
                      {!item.is_read && (
                        <button
                          type="button"
                          className="link-button"
                          onClick={() => markRead.mutate(item.id)}
                        >
                          Прочитано
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </QueryState>
        </div>
      )}
    </div>
  );
}
