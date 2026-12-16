import { useParams } from "react-router-dom";

import { adminApi } from "../../api/admin";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCatalogMutation } from "../../queries/admin";
import { useGenres, useMedia } from "../../queries/catalog";
import { MediaForm } from "./MediaForm";
import { toInput } from "./mediaDefaults";
import { SeasonsEditor } from "./SeasonsEditor";

export function MediaEditorPage() {
  const id = Number(useParams().id);
  const media = useMedia(id);
  const genres = useGenres();
  const update = useCatalogMutation((value: Parameters<typeof adminApi.updateMedia>[1]) =>
    adminApi.updateMedia(id, value),
  );
  return (
    <QueryState query={media}>
      {(detail) => (
        <div className="stack">
          <PageHeader title={detail.title} />
          <QueryState query={genres}>
            {(items) => (
              <MediaForm
                key={detail.id}
                initial={toInput(detail)}
                genres={items}
                kindLocked
                submitLabel="Зберегти"
                error={update.error}
                pending={update.isPending}
                onSubmit={(value) => update.mutate(value)}
              />
            )}
          </QueryState>
          {update.isSuccess && <p className="alert alert--success">Збережено</p>}
          {detail.kind === "SERIES" && <SeasonsEditor media={detail} />}
        </div>
      )}
    </QueryState>
  );
}
