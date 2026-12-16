import { api } from "./client";
import type {
  Me,
  MySubscription,
  NotificationPage,
  Payment,
  Plan,
  Profile,
  ProfileInput,
  Subscription,
} from "./types";

export const accountApi = {
  saveProfile: (data: ProfileInput) => api.put<Profile>("/me/profile", data),
  plans: () => api.get<Plan[]>("/plans"),
  mySubscription: () => api.get<MySubscription>("/me/subscription"),
  subscribe: (cardToken: string) =>
    api.post<Subscription>("/me/subscription", { card_token: cardToken }),
  cancelSubscription: () => api.delete<Subscription>("/me/subscription"),
  payments: () => api.get<Payment[]>("/me/payments"),
  notifications: () => api.get<NotificationPage>("/notifications", { limit: 20 }),
  markRead: (id: number | "all") =>
    id === "all"
      ? api.patch<{ updated: number }>("/notifications/read-all", {})
      : api.patch<unknown>(`/notifications/${id}/read`, {}),
};

export type { Me };
