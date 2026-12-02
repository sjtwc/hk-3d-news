import { useTranslation } from "react-i18next";
import type { MapFilters, Meta } from "../../lib/api/types";
import { PRESETS } from "../../features/map/filterState";
import { Button, Field } from "../ui";

export function FilterBar({
  meta,
  filters,
  onPreset,
  onToggleSource,
  onToggleTopic,
}: {
  meta?: Meta;
  filters: MapFilters;
  onPreset: (preset: "24h" | "7d" | "30d" | "all") => void;
  onToggleSource: (id: string) => void;
  onToggleTopic: (topic: string) => void;
}) {
  const { t } = useTranslation();
  return (
    <div className="filter-bar" role="group" aria-label={t("filters")}>
      <div className="row" role="group" aria-label={t("timeRange")}>
        {PRESETS.map((preset) => (
          <Button
            key={preset.id}
            className="chip"
            aria-pressed={filters.preset === preset.id}
            onClick={() => onPreset(preset.id)}
          >
            {t(
              preset.id === "24h"
                ? "last24h"
                : preset.id === "7d"
                  ? "last7d"
                  : preset.id === "30d"
                    ? "last30d"
                    : "allTime",
            )}
          </Button>
        ))}
      </div>
      <Field label={t("sources")} htmlFor="source-filter">
        <select
          id="source-filter"
          multiple
          size={3}
          value={filters.sourceIds}
          onChange={(event) => {
            const selected = Array.from(event.target.selectedOptions, (option) => option.value);
            const currently = new Set(filters.sourceIds);
            const next = new Set(selected);
            for (const id of [...currently, ...next]) {
              if (currently.has(id) !== next.has(id)) onToggleSource(id);
            }
          }}
        >
          {(meta?.sources ?? []).map((source) => (
            <option key={source.id} value={source.id}>
              {source.name}
            </option>
          ))}
        </select>
      </Field>
      <div className="row" role="group" aria-label={t("topics")}>
        {(meta?.topics ?? []).map((topic) => (
          <Button
            key={topic}
            className="chip"
            aria-pressed={filters.topics.includes(topic)}
            onClick={() => onToggleTopic(topic)}
          >
            {topic}
          </Button>
        ))}
      </div>
    </div>
  );
}
