# UI Contract — 3D News Geo-Map

**Feature**: `001-3d-news-geomap` | **Date**: 2026-12-03

This contract fixes the user-facing behavior that the API contract cannot express. It is binding for
the map, filters, detail panel, list alternative, and admin surface.

## 1. Global Layout

- Single-page application with two public views: **Map** (default) and **District list** (accessible
  alternative). An **Admin** area is reachable from a footer link and requires the admin token.
- Header: product name, English/Traditional Chinese language toggle, "Last updated" timestamp,
  link to the list view, link to admin.
- Design tokens are defined once in `frontend/src/styles/tokens.css` (color, spacing, typography,
  radius, shadow, motion, z-index). Components MUST consume tokens; literal colors/spacing in feature
  code are prohibited.
- Shared components live in `frontend/src/components/ui/` and are the only source of buttons, inputs,
  selects, dialogs, badges, skeletons, and toasts.
- Copy is externalized in `frontend/src/lib/i18n/` for `en` and `zh-Hant`. No user-facing string is
  hard-coded in a component.

## 2. Map View

### Camera and base map

- Initial camera fits the Hong Kong territory (all 18 districts visible) with a tilted 3D view
  (pitch ≈ 45–55°, bearing 0°). The camera MUST NOT show a world view as the landing state.
- Base map: MapLibre GL JS with a vector style and optional terrain. Attribution for the tile and
  terrain providers is always visible.
- Zoom range: territory overview to street level (min zoom fits Hong Kong; max zoom 18). Pitch
  0–60°, rotation enabled with a visible reset control.

### Markers

- Exactly one marker per district that has at least one matching article; districts with zero
  matches show no marker (FR-012).
- Geometry: an extruded hexagonal prism anchored at the district centroid, rendered with Three.js
  (`InstancedMesh`) through the MapLibre Three.js layer.
- Height: normalized article count using a logarithmic scale so one dominant district does not flatten
  the rest. `height_weight` (0–1) is supplied by the API; the client maps it to a fixed pixel range.
- Color: dominant topic from the design-token topic palette; a district with mixed topics uses the
  dominant topic color with a subtle neutral edge.
- Base footprint: constant per district, slightly inset from the district boundary so neighbouring
  markers do not overlap at the territory view.
- Hover/focus: raise opacity and show a label with the bilingual district name and article count.
- Selected: outlined marker plus a persistent detail panel; selecting another marker moves the panel.
- Markers remain anchored and selectable while the camera rotates, tilts, or crosses the
  globe/mercator transition.
- Reduced-motion preference disables idle animation and camera easing.

### Detail panel

- Shows: bilingual district name, article count, latest publication time, dominant topic, and a
  scrollable article list (headline, source name, publication date, language badge, external link).
- Every article link opens the original source in a new tab with `rel="noopener noreferrer"`.
- Shows a provenance note: "Locations are inferred from article text" plus a **Report** action
  (FR-026).
- Closing the panel returns focus to the selected marker or its list-view equivalent.

### Loading, empty, error, stale states (FR-018)

- **Loading**: map shell renders immediately; markers show a skeleton shimmer; a status message is
  announced via `aria-live="polite"`.
- **Empty (no articles at all)**: centered message explaining that no Hong Kong stories match yet,
  with the last successful update time.
- **Empty (filters)**: message "No stories match these filters" with a **Reset filters** action.
- **Error**: recoverable panel with a plain-language cause and **Retry**; the previous marker data
  remains visible with a "showing stale data" badge.
- **Stale**: if `last_updated` is older than 2× the shortest active refresh interval, show a warning
  badge but keep the map usable.

## 3. Filters and Search

- Time range: preset chips (24 hours, 7 days, 30 days, All) plus a custom range. Default: 7 days.
- Sources: multi-select with source names; default: all active sources.
- Topics: multi-select chips; default: all topics.
- District: bilingual search box that matches English name, Traditional Chinese name, and aliases.
  Selecting a result centers and highlights the district marker.
- Active filters appear as removable chips above the map. **Reset** clears all filters.
- Filter state is serialized to the URL (`?from=&to=&sources=&topics=&district=&q=`) and is
  shareable. Back/forward navigation restores prior filter states.
- Changing a filter refetches markers and articles; the map MUST remain interactive during the fetch.
  Requests are debounced (250 ms) and previous results stay visible until new data arrives.
- If a filter combination yields zero markers, the empty-filter state is shown (Section 2).

## 4. Accessible District List (Non-Visual Alternative)

- Route `/list` presents a semantic table (or definition list on small screens) of districts with:
  bilingual name, article count, latest publication time, dominant topic, and an expandable article
  list.
- All map tasks are achievable here: browse districts, search, filter by time/source/topic, open
  articles, and submit a report (FR-019).
- The list is keyboard operable with visible focus. Sorting is available by district name, article
  count, and recency; sort state is announced.
- The list reads the exact same filter state as the map, so switching views preserves context.
- Screen-reader-only text describes marker encoding for users who switch from the list to the map.

## 5. Accessibility (WCAG 2.2 AA)

- All controls have accessible names; icon-only buttons include visually hidden labels.
- Focus order follows the visual order; focus is never trapped except in modal dialogs, which restore
  focus on close.
- Color is never the only carrier of meaning: topic colors are paired with text labels in the legend
  and list; selected markers also use shape/outline.
- Text contrast ≥ 4.5:1 (normal) and ≥ 3:1 (large); UI component contrast ≥ 3:1.
- Keyboard shortcuts: `L` toggles list view, `/` focuses search, `Esc` closes the detail panel.
  Shortcuts are documented in a help dialog.
- The 3D canvas has an accessible fallback: a visually hidden live region announces the focused
  district and count; all actions are available in the list view.
- Motion respects `prefers-reduced-motion`.
- Automated axe checks run in Playwright for the map shell, list view, detail panel, and admin forms.

## 6. Bilingual Behavior

- Supported locales: `en` and `zh-Hant`. Default follows the browser locale, falling back to `en`.
- District names always display in the active locale, with the other script available in the detail
  panel and list.
- Dates use locale-aware formatting; relative times ("2 hours ago") are localized.
- Search accepts either script regardless of the active locale.
- Layout tolerates text expansion (zh-Hant and English) without clipping or overlapping controls.

## 7. Admin Surface

- **Source list**: name, domains, acquisition mode, topic, refresh interval, active state, last
  success, last error, consecutive failures. Status badges: Healthy, Failing, Paused.
- **Add/edit source**: fields per the API `SourceCreate`/`SourceUpdate`; client-side validation mirrors
  server rules (domain required, refresh interval 5–1440, RSS needs a feed URL, API needs a provider).
  Destructive actions require confirmation.
- **Source status**: recent ingestion runs with counts and errors; a **Run now** action queues an
  on-demand run and displays its status.
- Admin errors state what failed and what to do next; tokens are never displayed after entry.
- Admin forms are keyboard operable and pass the same axe checks as public views.

## 8. Performance Behavior

- The map engine (MapLibre + Three.js) is a lazy-loaded route chunk; the initial shell and list view
  load without it.
- Markers are rendered in a single `InstancedMesh`; only marker pick data is kept in JS memory.
- Filter changes do not recreate the map or the WebGL context.
- The application targets ≥30 fps during rotate/zoom with 18 markers and 1,000 loaded articles; a
  low-power fallback reduces terrain detail and disables idle animation rather than dropping below
  30 fps.
- Images/media in article lists are lazy-loaded; the UI never blocks on article thumbnails.

## 9. Traceability to Requirements

| UI behavior | Requirement |
|-------------|-------------|
| One marker per district, legend | FR-012, FR-013 |
| Detail panel with bilingual name and article links | FR-014, FR-022 |
| Time/source/topic filters and bilingual district search | FR-015, FR-016 |
| Last-updated and automatic refresh | FR-017 |
| Loading/empty/error/stale states | FR-018 |
| Accessible district list and keyboard operation | FR-019 |
| Report incorrect district | FR-026 |
| Admin source management and ingestion status | FR-020 |
| EN/zh-Hant copy and search | FR-027, SC-008 |
