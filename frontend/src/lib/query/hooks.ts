import { useQuery } from "@tanstack/react-query";
import type { MapFilters } from "../api/types";
import { api } from "../api/client";

export function queryKey(filters: MapFilters): string {
  return JSON.stringify({
    from: filters.from,
    to: filters.to,
    sourceIds: filters.sourceIds,
    topics: filters.topics,
    district: filters.district,
  });
}

export function useMeta() {
  return useQuery({ queryKey: ["meta"], queryFn: api.getMeta });
}

export function useDistricts() {
  return useQuery({ queryKey: ["districts"], queryFn: api.getDistricts, staleTime: Infinity });
}

export function useMarkers(filters: MapFilters) {
  return useQuery({
    queryKey: ["markers", queryKey(filters)],
    queryFn: () => api.getMarkers(filters),
    placeholderData: (previous) => previous,
  });
}

export function useDistrictArticles(code: string | undefined, filters: MapFilters) {
  return useQuery({
    queryKey: ["articles", code, queryKey(filters)],
    queryFn: () => api.getDistrictArticles(code!, filters),
    enabled: Boolean(code),
    placeholderData: (previous) => previous,
  });
}
