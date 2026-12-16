import { useAuth } from "../../auth/useAuth";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useChangeRole, useUsers } from "../../queries/admin";
import { formatDate } from "../../utils/format";

export function UsersAdminPage() {
  const { user: me } = useAuth();
  const query = useUsers();
  const change = useChangeRole();
  return (
    <div className="stack">
      <PageHeader title="Користувачі" />
      {change.isError && <ErrorMessage error={change.error} />}
      <QueryState query={query} empty={(page) => page.items.length === 0}>
        {(page) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Ім'я</th>
                  <th>Email</th>
                  <th>Зареєстровано</th>
                  <th>Роль</th>
                </tr>
              </thead>
              <tbody>
                {page.items.map((user) => (
                  <tr key={user.id}>
                    <td>{user.display_name}</td>
                    <td>{user.email}</td>
                    <td>{formatDate(user.created_at)}</td>
                    <td>
                      <select
                        aria-label={`Роль ${user.email}`}
                        value={user.role}
                        disabled={user.id === me?.id || change.isPending}
                        onChange={(event) =>
                          change.mutate({
                            id: user.id,
                            role: event.target.value as "USER" | "ADMIN",
                          })
                        }
                      >
                        <option value="USER">Користувач</option>
                        <option value="ADMIN">Адміністратор</option>
                      </select>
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
