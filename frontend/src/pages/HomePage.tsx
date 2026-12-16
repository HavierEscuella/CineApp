import { Link } from "react-router-dom";

import type { SortBy } from "../api/types";
import { PageHeader } from "../components/widgets";
import { PosterCard } from "../components/PosterCard";
import { PosterRow } from "../components/PosterRow";
import { QueryState } from "../components/QueryState";
import { useAuth } from "../auth/useAuth";
import { useHistory, useRecommendations, useSearch } from "../queries/catalog";
import { percent } from "../utils/format";
import { formatClock } from "../utils/media";

const SHELF_SIZE = 12;

function Shelf({ title, sort }: { title: string; sort: SortBy }) {
  const query = useSearch({ sort, limit: SHELF_SIZE });
  return (
    <QueryState query={query} empty={(page) => page.items.length === 0}>
      {(page) => <PosterRow title={title} items={page.items} />}
    </QueryState>
  );
}

function ContinueWatching() {
  const query = useHistory();
  return (
    <QueryState query={query}>
      {(items) => {
        const unfinished = items.filter((item) => !item.completed);
        if (unfinished.length === 0) return null;
        return (
          <section className="shelf" aria-label="Продовжити перегляд">
            <div className="row shelf__head">
              <h2>Продовжити перегляд</h2>
              <Link to="/history">Уся історія</Link>
            </div>
            <div className="shelf__items">
              {unfinished.map((item) => (
                <PosterCard
                  key={item.media.id}
                  media={item.media}
                  caption={`Зупинились на ${formatClock(item.position_sec)}`}
                  progress={percent(item.position_sec, item.duration_sec)}
                />
              ))}
            </div>
          </section>
        );
      }}
    </QueryState>
  );
}

export function HomePage() {
  const { user } = useAuth();
  const recommendations = useRecommendations();
  return (
    <div className="stack">
      <PageHeader title={`Вітаємо, ${user?.display_name ?? ""}!`} />
      <ContinueWatching />
      <QueryState query={recommendations} empty={(items) => items.length === 0}>
        {(items) => <PosterRow title="Рекомендовано вам" items={items.map((item) => item.media)} />}
      </QueryState>
      <Shelf title="Новинки" sort="NEWEST" />
      <Shelf title="Найвищий рейтинг" sort="RATING" />
      <Shelf title="Популярне зараз" sort="POPULAR" />
    </div>
  );
}
