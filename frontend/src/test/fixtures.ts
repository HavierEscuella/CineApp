import type {
  MediaCard,
  MediaDetail,
  MySubscription,
  NotificationPage,
  Plan,
  Report,
} from "../api/types";

export const DRAMA = { id: 1, name: "Драма" };

export const FILM: MediaCard = {
  id: 10,
  kind: "FILM",
  title: "Паразити",
  year: 2019,
  country: "Південна Корея",
  poster_url: "",
  rating: 8.5,
  is_premium: false,
  genres: [DRAMA],
};

export const PREMIUM_FILM: MediaCard = { ...FILM, id: 11, title: "Дюна", is_premium: true };

export const FILM_DETAIL: MediaDetail = {
  ...FILM,
  description: "Бідна родина проникає в дім заможних.",
  max_quality: "1080p",
  total_duration_min: 132,
  playable_count: 1,
  view_count: 5,
  user_rating: 8,
  votes: 2,
  seasons: [],
  viewer: { is_favorite: false, my_rating: null, resume_episode_id: null, resume_position_sec: 0 },
};

export const SERIES_DETAIL: MediaDetail = {
  ...FILM_DETAIL,
  id: 20,
  kind: "SERIES",
  title: "Шерлок",
  total_duration_min: 176,
  playable_count: 2,
  seasons: [
    {
      id: 1,
      number: 1,
      title: "",
      episodes: [
        { id: 101, number: 1, title: "Етюд у рожевих тонах", duration_min: 88 },
        { id: 102, number: 2, title: "Сліпий банкір", duration_min: 88 },
      ],
    },
  ],
};

export const FREE_PLAN: Plan = {
  type: "FREE",
  title: "Безкоштовний",
  price_uah: 0,
  period_days: 0,
  allows_premium_content: false,
  max_quality: "720p",
  has_ads: true,
};

export const PREMIUM_PLAN: Plan = {
  type: "PREMIUM",
  title: "Преміум",
  price_uah: 199,
  period_days: 30,
  allows_premium_content: true,
  max_quality: "2160p",
  has_ads: false,
};

export const FREE_SUBSCRIPTION: MySubscription = { plan: FREE_PLAN, subscription: null };

export const NO_NOTIFICATIONS: NotificationPage = { items: [], total: 0, unread: 0 };

export const REPORT: Report = {
  title: "Найпопулярніші фільми та серіали",
  period: { from: "2026-12-01", to: "2026-12-17" },
  columns: [
    { key: "title", title: "Назва" },
    { key: "kind", title: "Тип" },
    { key: "views", title: "Переглядів" },
  ],
  rows: [{ title: "Паразити", kind: "FILM", views: 7 }],
  chart: {
    x_key: "title",
    series: [{ key: "views", title: "Переглядів", kind: "bar" }],
    points: [{ title: "Паразити", kind: "FILM", views: 7 }],
  },
};
