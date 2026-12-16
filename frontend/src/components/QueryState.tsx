import type { UseQueryResult } from "@tanstack/react-query";
import type { ReactNode } from "react";

import { ErrorMessage } from "./ErrorMessage";
import { Loader } from "./Loader";

interface Props<T> {
  query: UseQueryResult<T>;
  children: (data: T) => ReactNode;
  empty?: (data: T) => boolean;
  emptyText?: string;
}

/** Shows the loading and error states of a query, then renders its data. */
export function QueryState<T>({
  query,
  children,
  empty,
  emptyText = "Даних поки немає.",
}: Props<T>) {
  if (query.isPending) return <Loader />;
  if (query.isError) return <ErrorMessage error={query.error} onRetry={() => query.refetch()} />;
  if (empty?.(query.data)) return <p className="muted">{emptyText}</p>;
  return <>{children(query.data)}</>;
}
