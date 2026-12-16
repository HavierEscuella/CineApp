import { Link } from "react-router-dom";

import { PosterCard } from "../../components/PosterCard";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useFavorites } from "../../queries/catalog";

export function FavoritesPage() {
  const query = useFavorites();
  return (
    <div className="stack">
      <PageHeader title="Вибране" />
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="У вибраному поки порожньо. Додавайте фільми кнопкою «У вибране»."
      >
        {(items) => (
          <div className="poster-grid">
            {items.map((media) => (
              <PosterCard key={media.id} media={media} />
            ))}
          </div>
        )}
      </QueryState>
      <Link to="/catalog">Перейти до каталогу</Link>
    </div>
  );
}
