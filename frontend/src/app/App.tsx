import { useEffect } from "react";
import { NavLink } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useMeta } from "../lib/query/hooks";
import { AppRoutes } from "./router";

export function App() {
  const { t, i18n } = useTranslation();
  const meta = useMeta();
  const isChinese = i18n.language.startsWith("zh");

  useEffect(() => {
    document.documentElement.lang = isChinese ? "zh-Hant" : "en";
  }, [isChinese]);

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1 className="app-title">{t("appName")}</h1>
        <nav className="nav-links" aria-label="Primary">
          <NavLink
            to="/"
            end
            className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
          >
            {t("map")}
          </NavLink>
          <NavLink to="/list" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
            {t("list")}
          </NavLink>
          <NavLink to="/admin" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
            {t("admin")}
          </NavLink>
        </nav>
        <div className="header-meta">
          {meta.data ? (
            <span>
              {t("lastUpdated")}: {new Date(meta.data.last_updated).toLocaleString()}
            </span>
          ) : null}
          <button
            type="button"
            className="btn"
            onClick={() => i18n.changeLanguage(isChinese ? "en" : "zh-Hant")}
            aria-label={t("language")}
          >
            {isChinese ? "EN" : "中文"}
          </button>
        </div>
      </header>
      <AppRoutes />
    </div>
  );
}
