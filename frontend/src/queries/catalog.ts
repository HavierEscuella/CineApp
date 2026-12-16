import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { catalogApi, viewerApi, type MediaFilters } from "../api/catalog";
import { keys } from "./keys";

export const useGenres = () => useQuery({ queryKey: keys.genres, queryFn: catalogApi.genres });

export const useCatalogFilters = () =>
  useQuery({ queryKey: keys.filters, queryFn: catalogApi.filters });

export const useSearch = (filters: MediaFilters) =>
  useQuery({
    queryKey: keys.search(filters),
    queryFn: () => catalogApi.search(filters),
    placeholderData: keepPreviousData,
  });

export const useMedia = (id: number) =>
  useQuery({ queryKey: keys.media(id), queryFn: () => catalogApi.detail(id) });

export const useRecommendations = () =>
  useQuery({ queryKey: keys.recommendations, queryFn: () => catalogApi.recommendations() });

export const useHistory = () => useQuery({ queryKey: keys.history, queryFn: viewerApi.history });

export const useFavorites = () =>
  useQuery({ queryKey: keys.favorites, queryFn: viewerApi.favorites });

/** Favourite flag and rating change the title page, the favourites list and recommendations. */
export function useTitleActions(mediaId: number) {
  const queryClient = useQueryClient();
  const refresh = async () => {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: keys.media(mediaId) }),
      queryClient.invalidateQueries({ queryKey: keys.favorites }),
      queryClient.invalidateQueries({ queryKey: keys.recommendations }),
    ]);
  };
  const favorite = useMutation({
    mutationFn: (isFavorite: boolean) =>
      isFavorite ? viewerApi.removeFavorite(mediaId) : viewerApi.addFavorite(mediaId),
    onSuccess: refresh,
  });
  const rate = useMutation({
    mutationFn: (score: number | null) =>
      score === null ? viewerApi.removeRating(mediaId) : viewerApi.rate(mediaId, score),
    onSuccess: refresh,
  });
  return { favorite, rate };
}

export function useClearHistory() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: viewerApi.clearHistory,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.history }),
  });
}
