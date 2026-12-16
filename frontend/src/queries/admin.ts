import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { adminApi, type ReportName } from "../api/admin";
import type { Period } from "../api/types";
import { keys } from "./keys";

export const useUsers = () => useQuery({ queryKey: keys.users, queryFn: adminApi.users });

export const useAdminSubscriptions = () =>
  useQuery({ queryKey: keys.adminSubscriptions, queryFn: adminApi.subscriptions });

export const useReport = (name: ReportName, period: Period) =>
  useQuery({ queryKey: keys.report(name, period), queryFn: () => adminApi.report(name, period) });

/** A mutation that refreshes the catalog caches (lists, filters, genres, title pages). */
export function useCatalogMutation<TInput, TResult>(
  mutationFn: (input: TInput) => Promise<TResult>,
) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["catalog"] });
      void queryClient.invalidateQueries({ queryKey: ["media"] });
      void queryClient.invalidateQueries({ queryKey: keys.genres });
      void queryClient.invalidateQueries({ queryKey: keys.recommendations });
    },
  });
}

export function useChangeRole() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, role }: { id: number; role: "USER" | "ADMIN" }) =>
      adminApi.changeRole(id, role),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.users }),
  });
}

export function useRunExpiryJob() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: adminApi.runExpiryJob,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.adminSubscriptions }),
  });
}
