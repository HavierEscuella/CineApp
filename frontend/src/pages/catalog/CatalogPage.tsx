import { useState } from "react";
import { useLocation } from "react-router-dom";

import type { MediaFilters } from "../../api/catalog";
import { Pagination } from "../../components/Pagination";
import { PosterCard } from "../../components/PosterCard";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCatalogFilters, useSearch } from "../../queries/catalog";
import { useDebounced } from "../../utils/useDebounced";
import { FiltersForm } from "./FiltersForm";

const PAGE_SIZE = 18;

export function CatalogPage() {
  const options = useCatalogFilters();
  // A genre chip on a title page links here with the genre in the navigation state.
  const preset = (useLocation().state as { genre?: number } | null)?.genre;
  const [filters, setFilters] = useState<MediaFilters>({
    sort: "NEWEST",
    offset: 0,
    genre_id: preset ?? "",
  });
  // Typing in the search box must not fire a request per keystroke.
  const requested = useDebounced(filters);
  const results = useSearch({ ...requested, limit: PAGE_SIZE });

  return (
    <div className="stack">
      <PageHeader title="Каталог" />
      <QueryState query={options}>
        {(data) => <FiltersForm options={data} value={filters} onChange={setFilters} />}
      </QueryState>
      <QueryState
        query={results}
        empty={(page) => page.items.length === 0}
        emptyText="Нічого не знайдено. Спробуйте змінити фільтри."
      >
        {(page) => (
          <>
            <p className="muted">Знайдено: {page.total}</p>
            <div className="poster-grid">
              {page.items.map((media) => (
                <PosterCard key={media.id} media={media} />
              ))}
            </div>
            <Pagination
              total={page.total}
              limit={PAGE_SIZE}
              offset={filters.offset ?? 0}
              onChange={(offset) => setFilters({ ...filters, offset })}
            />
          </>
        )}
      </QueryState>
    </div>
  );
}
