import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import type { Marker } from "../../lib/api/types";
import { useDistrictArticles, useMarkers, useMeta } from "../../lib/query/hooks";
import { useDebouncedFilters } from "../../lib/query/useDebouncedFilters";
import { FilterBar } from "../../components/filters/FilterBar";
import { Skeleton } from "../../components/ui";
import { useMapFilters } from "../map/useMapFilters";

type Sort = "name" | "count" | "recent";

export function DistrictListPage() {
  const { t, i18n } = useTranslation();
  const { filters, setPreset, toggleSource, toggleTopic, reset } = useMapFilters();
  const debouncedFilters = useDebouncedFilters(filters);
  const markers = useMarkers(debouncedFilters);
  const meta = useMeta();
  const [sort, setSort] = useState<Sort>("count");
  const [expanded, setExpanded] = useState<string | undefined>();
  const articles = useDistrictArticles(expanded, debouncedFilters);
  const [params] = useSearchParams();

  const rows = useMemo(() => {
    const items = [...(markers.data?.items ?? [])];
    items.sort((left, right) => {
      if (sort === "name") return left.name_en.localeCompare(right.name_en);
      if (sort === "recent") {
        return new Date(right.latest_published_at).getTime() - new Date(left.latest_published_at).getTime();
      }
      return right.article_count - left.article_count;
    });
    return items;
  }, [markers.data, sort]);

  const name = (marker: Marker) =>
    i18n.language.startsWith("zh") ? marker.name_zh_hant : marker.name_en;

  return (
    <main className="list-page">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <h1 style={{ marginBottom: "var(--space-1)" }}>{t("districts")}</h1>
          <p className="muted">{t("listHelp")}</p>
        </div>
        <Link className="btn" to={`/${params.toString() ? `?${params.toString()}` : ""}`}>
          {t("viewMap")}
        </Link>
      </div>
      <FilterBar
        meta={meta.data}
        filters={filters}
        onPreset={setPreset}
        onToggleSource={toggleSource}
        onToggleTopic={toggleTopic}
      />
      <div className="row" style={{ marginTop: "var(--space-4)" }}>
        <label className="field" htmlFor="sort">
          <span>{t("sortBy")}</span>
          <select id="sort" value={sort} onChange={(event) => setSort(event.target.value as Sort)}>
            <option value="count">{t("sortCount")}</option>
            <option value="name">{t("sortName")}</option>
            <option value="recent">{t("sortRecent")}</option>
          </select>
        </label>
      </div>
      {markers.isLoading ? <Skeleton lines={8} /> : null}
      {markers.isError ? (
        <div className="state state--error" role="alert">
          <p>{t("error")}</p>
        </div>
      ) : null}
      {markers.data && rows.length === 0 ? (
        <div className="state">
          <p>{t("emptyFilters")}</p>
          <button type="button" className="btn" onClick={reset}>
            {t("reset")}
          </button>
        </div>
      ) : null}
      {rows.length > 0 ? (
        <table className="data-table">
          <caption className="sr-only">{t("districts")}</caption>
          <thead>
            <tr>
              <th scope="col">{t("districts")}</th>
              <th scope="col">{t("articles")}</th>
              <th scope="col">{t("latest")}</th>
              <th scope="col">{t("topic")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((marker) => (
              <tr key={marker.district_code}>
                <th scope="row">
                  <button
                    type="button"
                    className="btn"
                    aria-expanded={expanded === marker.district_code}
                    onClick={() =>
                      setExpanded(
                        expanded === marker.district_code ? undefined : marker.district_code,
                      )
                    }
                  >
                    {name(marker)}
                  </button>
                </th>
                <td>{marker.article_count}</td>
                <td>{new Date(marker.latest_published_at).toLocaleString()}</td>
                <td>{marker.dominant_topic ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
      {expanded ? (
        <section aria-live="polite" style={{ marginTop: "var(--space-4)" }}>
          <h2>{t("articles")}</h2>
          {articles.isLoading ? <Skeleton lines={3} /> : null}
          <ul className="article-list">
            {(articles.data?.items ?? []).map((article) => (
              <li key={article.id} className="article-card">
                <h3>
                  <a href={article.url} target="_blank" rel="noopener noreferrer">
                    {article.title}
                  </a>
                </h3>
                <p>
                  {article.source.name} · {new Date(article.published_at).toLocaleString()}
                </p>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </main>
  );
}
