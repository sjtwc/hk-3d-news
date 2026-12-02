import { useCallback, useMemo } from "react";
import { useSearchParams } from "react-router-dom";
import type { MapFilters } from "../../lib/api/types";
import {
  applyPreset,
  parseFilters,
  serializeFilters,
  toggleValue,
  type Preset,
} from "./filterState";

export function useMapFilters(): {
  filters: MapFilters;
  setPreset: (preset: Exclude<Preset, "custom">) => void;
  toggleSource: (id: string) => void;
  toggleTopic: (topic: string) => void;
  setDistrict: (code: string | undefined) => void;
  setQuery: (query: string) => void;
  reset: () => void;
} {
  const [params, setParams] = useSearchParams();
  const filters = useMemo(() => parseFilters(params), [params]);

  const update = useCallback(
    (next: MapFilters) => setParams(serializeFilters(next), { replace: true }),
    [setParams],
  );

  return {
    filters,
    setPreset: (preset) => update(applyPreset(filters, preset)),
    toggleSource: (id) => update({ ...filters, sourceIds: toggleValue(filters.sourceIds, id) }),
    toggleTopic: (topic) => update({ ...filters, topics: toggleValue(filters.topics, topic) }),
    setDistrict: (code) =>
      update({ ...filters, district: code, q: code ? filters.q : undefined }),
    setQuery: (query) => update({ ...filters, q: query }),
    reset: () => setParams(new URLSearchParams(), { replace: true }),
  };
}
