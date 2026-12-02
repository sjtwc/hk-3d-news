import { useState } from "react";
import { useTranslation } from "react-i18next";
import { api } from "../../lib/api/client";
import { useDistrictArticles, useDistricts, useMarkers, useMeta } from "../../lib/query/hooks";
import { useDebouncedFilters } from "../../lib/query/useDebouncedFilters";
import { DistrictDetailPanel } from "../../components/district-detail/DistrictDetailPanel";
import { DistrictSearch } from "../../components/filters/DistrictSearch";
import { EmptyFilterState } from "../../components/filters/EmptyFilterState";
import { FilterBar } from "../../components/filters/FilterBar";
import { MarkerLegend } from "../../components/map/MarkerLegend";
import { NewsMap } from "../../components/map/NewsMap";
import { Button, Skeleton } from "../../components/ui";
import { useMapFilters } from "./useMapFilters";

export function MapPage() {
  const { t } = useTranslation();
  const { filters, setPreset, toggleSource, toggleTopic, setDistrict, reset } = useMapFilters();
  const debouncedFilters = useDebouncedFilters(filters);
  const markers = useMarkers(debouncedFilters);
  const meta = useMeta();
  const districts = useDistricts();
  const [selectedCode, setSelectedCode] = useState<string | undefined>(filters.district);
  const selectedMarker = markers.data?.items.find(
    (marker) => marker.district_code === selectedCode,
  );
  const articles = useDistrictArticles(selectedCode, debouncedFilters);

  const handleReport = async (
    reason: "wrong_district" | "not_a_place" | "out_of_scope" | "other",
    note?: string,
  ) => {
    if (!selectedMarker) return;
    await api.submitReport({
      district_code: selectedMarker.district_code,
      reason,
      note,
    });
  };

  return (
    <div className="map-page">
      <div style={{ position: "relative", minHeight: 0 }}>
        <NewsMap markers={markers.data?.items ?? []} onSelect={setSelectedCode} />
        <FilterBar
          meta={meta.data}
          filters={filters}
          onPreset={setPreset}
          onToggleSource={toggleSource}
          onToggleTopic={toggleTopic}
        />
      </div>
      <aside className="side-panel">
        <DistrictSearch
          districts={districts.data?.districts ?? []}
          onSelect={(code) => {
            setDistrict(code);
            setSelectedCode(code);
          }}
        />
        {markers.isLoading ? <Skeleton lines={5} /> : null}
        {markers.isError ? (
          <div className="state state--error" role="alert">
            <p>{t("error")}</p>
            <Button onClick={() => markers.refetch()}>{t("retry")}</Button>
          </div>
        ) : null}
        {markers.data && markers.data.items.length === 0 ? (
          <EmptyFilterState onReset={reset} />
        ) : null}
        {selectedMarker ? (
          <DistrictDetailPanel
            marker={selectedMarker}
            articles={articles.data?.items}
            isLoading={articles.isLoading}
            onClose={() => setSelectedCode(undefined)}
            onReport={handleReport}
          />
        ) : (
          <div className="stack" style={{ marginTop: "var(--space-4)" }}>
            <p className="muted">{t("selectDistrict")}</p>
            <MarkerLegend topics={meta.data?.topics ?? []} />
            {markers.data ? (
              <p className="muted">
                {t("lastUpdated")}: {new Date(markers.data.last_updated).toLocaleString()}
              </p>
            ) : null}
          </div>
        )}
      </aside>
    </div>
  );
}
