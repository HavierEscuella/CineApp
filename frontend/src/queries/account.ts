import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { accountApi } from "../api/account";
import { useAuth } from "../auth/useAuth";
import { keys } from "./keys";

export const usePlans = () => useQuery({ queryKey: keys.plans, queryFn: accountApi.plans });

export const useMySubscription = () =>
  useQuery({ queryKey: keys.subscription, queryFn: accountApi.mySubscription });

export const usePayments = () =>
  useQuery({ queryKey: keys.payments, queryFn: accountApi.payments });

export const useNotifications = () =>
  useQuery({
    queryKey: keys.notifications,
    queryFn: accountApi.notifications,
    refetchInterval: 60_000,
  });

export function useMarkRead() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: accountApi.markRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.notifications }),
  });
}

/** Buying or cancelling Premium changes the plan, the payment list and the notifications. */
export function useSubscriptionActions() {
  const queryClient = useQueryClient();
  const refresh = () =>
    Promise.all(
      [keys.subscription, keys.payments, keys.notifications].map((queryKey) =>
        queryClient.invalidateQueries({ queryKey }),
      ),
    );
  const subscribe = useMutation({ mutationFn: accountApi.subscribe, onSettled: refresh });
  const cancel = useMutation({ mutationFn: accountApi.cancelSubscription, onSettled: refresh });
  return { subscribe, cancel };
}

export function useSaveProfile() {
  const { refresh } = useAuth();
  return useMutation({
    mutationFn: accountApi.saveProfile,
    onSuccess: () => refresh(),
  });
}
