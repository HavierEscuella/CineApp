import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { adminApi } from "../../api/admin";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCatalogMutation } from "../../queries/admin";
import { useGenres, useSearch } from "../../queries/catalog";
import { KIND_LABELS } from "../../utils/media";
import { MediaForm } from "./MediaForm";
import { EMPTY_MEDIA } from "./mediaDefaults";

const LIST_SIZE = 100;

export function MediaAdminPage() {
  const navigate = useNavigate();
  const [creating, setCreating] = useState(false);
  const titles = useSearch({ sort: "TITLE", limit: LIST_SIZE });
  const genres = useGenres();
  const create = useCatalogMutation(adminApi.createMedia);
  const remove = useCatalogMutation(adminApi.deleteMedia);

  return (
    <div className="stack">
      <PageHeader
        title="Фільми й серіали"
        actions={
          <button type="button" className="btn btn--primary" onClick={() => setCreating(!creating)}>
            {creating ? "Закрити" : "Додати"}
          </button>
        }
      />
      {creating && (
        <QueryState query={genres}>
          {(items) => (
            <MediaForm
              initial={EMPTY_MEDIA}
              genres={items}
              submitLabel="Створити"
              error={create.error}
              pending={create.isPending}
              onSubmit={(value) =>
                create.mutate(value, { onSuccess: (media) => navigate(`/admin/media/${media.id}`) })
              }
            />
          )}
        </QueryState>
      )}
      <QueryState query={titles} empty={(page) => page.items.length === 0}>
        {(page) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Назва</th>
                  <th>Тип</th>
                  <th>Рік</th>
                  <th>Доступ</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {page.items.map((media) => (
                  <tr key={media.id}>
                    <td>
                      <Link to={`/admin/media/${media.id}`}>{media.title}</Link>
                    </td>
                    <td>{KIND_LABELS[media.kind]}</td>
                    <td>{media.year}</td>
                    <td>{media.is_premium ? "Преміум" : "Відкритий"}</td>
                    <td>
                      <button
                        type="button"
                        className="link-button"
                        disabled={remove.isPending}
                        onClick={() => {
                          if (window.confirm(`Видалити «${media.title}»?`)) remove.mutate(media.id);
                        }}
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
