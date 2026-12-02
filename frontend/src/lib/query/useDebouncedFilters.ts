import { useEffect, useState } from "react";
import type { MapFilters } from "../api/types";

export function useDebouncedFilters(filters: MapFilters, delay = 250): MapFilters {
  const [debounced, setDebounced] = useState(filters);
  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(filters), delay);
    return () => window.clearTimeout(timer);
  }, [filters, delay]);
  return debounced;
}
