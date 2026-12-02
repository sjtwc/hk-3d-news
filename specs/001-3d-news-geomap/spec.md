# Feature Specification: 3D News Geo-Map

**Feature Branch**: `001-3d-news-geomap`

**Created**: 2026-12-03

**Status**: Draft

**Input**: User description: "Build a 3D map that crawls news articles, extracts the geographic locations mentioned, and plots them as 3D markers on a map."

## Clarifications

### Session 2026-12-03

- Q: When you say focus the scale on Hong Kong first, what should the map actually show? → A: Hong Kong news sources and Hong Kong locations only; the map opens focused on Hong Kong.
- Q: How should the first release decide which sources it collects from? → A: Curated Hong Kong news outlets; RSS or API sources are preferred, and web pages are used only as a fallback.
- Q: Which languages must the first release extract locations from? → A: Traditional Chinese and English.
- Q: At what geographic granularity should Hong Kong markers be placed? → A: The 18 official districts of Hong Kong.
- Q: What makes a story count as "about Hong Kong" for inclusion? → A: Rolled back to Hong Kong news sources; retain stories that reference at least one Hong Kong district or place.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Explore Hong Kong news by district on a 3D map (Priority: P1)

A reader opens the map and sees an interactive 3D view of Hong Kong with markers rising from the
districts currently appearing in the news. The reader rotates and zooms, and selects a marker to see
the district name, how many stories mention it, and the source articles behind it.

**Why this priority**: This is the core product promise. Without a working Hong Kong map populated
from extracted locations, no other capability delivers value.

**Independent Test**: Seed the system with Hong Kong articles containing known district and landmark
names in Traditional Chinese and English. Open the map and confirm that markers appear on the correct
districts, encode story volume or recency, and reveal the correct source articles when selected.

**Acceptance Scenarios**:

1. **Given** Hong Kong articles that mention recognized districts or landmarks, **When** a user opens
   the map, **Then** a marker appears on each matching district and a legend explains what marker
   height, size, and color represent.
2. **Given** a district marker, **When** the user selects it, **Then** a detail panel shows the
   district name in English and Traditional Chinese, the number of contributing articles, and each
   article's headline, source, publication date, and link to the original.
3. **Given** the map is open, **When** it finishes loading, **Then** the camera is centered on Hong
   Kong and no locations outside Hong Kong are plotted.
4. **Given** the user rotates, tilts, or zooms the map, **When** the view changes, **Then** every
   marker stays anchored to its district and remains selectable.
5. **Given** a district has no matching articles, **When** the user views the map, **Then** that
   district shows no marker and the map still renders normally.

---

### User Story 2 - Filter and search the map by time, source, topic, and district (Priority: P2)

A reader narrows the map to what matters now: the last day of coverage, a preferred outlet, or a
topic such as politics or transport. The reader can also search for a district and jump straight to
it.

**Why this priority**: News volume makes an unfiltered map noisy. Filtering turns the map from a demo
into a usable daily tool for Hong Kong readers.

**Independent Test**: Load articles from multiple Hong Kong sources and dates, apply each filter
independently and in combination, and verify that markers and counts reflect only matching articles.

**Acceptance Scenarios**:

1. **Given** the map is populated, **When** the user selects a time range, **Then** only districts
   with at least one article in that range remain, and counts and the legend update.
2. **Given** the map is populated, **When** the user selects one or more sources, **Then** markers
   reflect only articles from those sources.
3. **Given** the user selects one or more topics, **When** the filter is applied, **Then** only
   districts supported by articles in those topics remain.
4. **Given** the user searches for a district name in English or Traditional Chinese, **When** a
   match exists, **Then** the map centers on that district and highlights its marker.
5. **Given** filters produce no matching articles, **When** the map updates, **Then** an empty state
   explains that no stories match and offers a one-action reset.

---

### User Story 3 - Configure Hong Kong sources and monitor news ingestion (Priority: P3)

An administrator adds or removes Hong Kong news sources, preferring structured feeds or APIs over
web pages, and checks whether collection is healthy. When a source fails, the administrator sees the
failure and its cause while every other source keeps working.

**Why this priority**: The map is only as good as its inputs. Source management and health visibility
keep Hong Kong coverage fresh and make failures diagnosable, but the product is still demonstrable
without it.

**Independent Test**: Add a valid Hong Kong source, trigger collection, and confirm its articles
appear. Break one source and confirm it reports an error while other sources continue to ingest.

**Acceptance Scenarios**:

1. **Given** the administrator provides a valid Hong Kong news source, **When** it is saved, **Then**
   the source is listed as active and is included in the next collection cycle.
2. **Given** a source offers both a structured feed or API and a web page, **When** it is configured,
   **Then** the structured option is used and the web page is not collected from by default.
3. **Given** a source is unreachable or malformed, **When** a collection cycle runs, **Then** that
   source is marked as failing with the last error and last successful time, and other sources
   continue to collect.
4. **Given** a healthy configured source publishes a new Hong Kong article, **When** the refresh
   interval elapses, **Then** its districts appear on the map.
5. **Given** the same article is available from two sources, **When** both are collected, **Then**
   the article is counted once and its original source is preserved.

---

### Edge Cases

- **District name variants** (for example, "Central" versus "Central and Western District", or
  English versus Traditional Chinese names): the system maps all recognized variants to the same
  canonical district.
- **Landmark or building names** (for example, a stadium, hospital, or estate): the system resolves
  the landmark to its containing district rather than creating a separate point.
- **Ambiguous names** (for example, "Central" as both a district reference and a generic word): the
  system uses surrounding context to decide whether a district is meant and records a confidence
  score.
- **Non-place homographs** (for example, a surname, company, or common noun that matches a district
  name): the system does not treat the term as a location unless context indicates a geographic
  reference.
- **Multiple districts in one article**: each distinct district is recorded once per article;
  repeated mentions do not inflate counts.
- **Out-of-Hong-Kong locations**: places outside Hong Kong are not plotted, even when an eligible
  story mentions them.
- **Duplicate or syndicated articles**: near-identical copies are deduplicated and counted once.
- **Failed location resolution**: the article is retained and retried, and no approximate or invented
  district is plotted.
- **Source outage or malformed feed**: the failure is isolated to that source and reported.
- **Paywalled or login-gated content**: the system does not bypass access controls; the source is
  reported as unsupported or limited.
- **Unsupported languages**: articles in languages other than Traditional Chinese or English are
  recorded but excluded from location extraction, with this limitation visible to the administrator.
- **Article edited or removed at the source**: the stored copy is marked stale and the original link
  is retained; stale content is excluded from current views after a defined period.
- **High marker density**: because markers are limited to 18 districts, markers never overlap at the
  territory view and remain individually selectable at every zoom level.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Administrators MUST be able to add, edit, pause, and remove Hong Kong news sources,
  specifying a display name, source type (structured feed, API, or web page), topic, and refresh
  interval.
- **FR-002**: The system MUST prefer a structured feed or API for a source whenever one is available,
  and MUST use web-page collection only for sources that offer neither.
- **FR-003**: The system MUST collect new articles from active sources on the configured schedule and
  MUST support an on-demand collection run for an administrator.
- **FR-004**: For each collected article, the system MUST capture the headline, body text, source,
  publication timestamp, canonical link, and language.
- **FR-005**: The system MUST retain an article only when it references at least one Hong Kong
  district or Hong Kong place.
- **FR-006**: The system MUST deduplicate identical and syndicated articles, counting each story once
  while preserving its original source.
- **FR-007**: The system MUST detect Hong Kong district and landmark mentions in Traditional Chinese
  and English article text, and MUST avoid treating non-geographic homographs as locations.
- **FR-008**: The system MUST resolve each accepted mention to one of the 18 official Hong Kong
  districts, using canonical English and Traditional Chinese names and recognized aliases.
- **FR-009**: The system MUST assign a confidence score to each resolved mention and MUST NOT plot
  mentions below the configured confidence threshold as certain markers.
- **FR-010**: The system MUST record each district at most once per article, regardless of how many
  times it is mentioned.
- **FR-011**: The system MUST NOT plot any location outside Hong Kong.
- **FR-012**: The system MUST display an interactive 3D map opening on a Hong Kong extent, with one
  marker per plotted district positioned at that district's representative location.
- **FR-013**: The system MUST visually encode article volume, recency, or topic through marker height,
  size, or color, and MUST provide a legend that explains the encoding.
- **FR-014**: Selecting a marker MUST reveal the district name in English and Traditional Chinese,
  the contributing article count, and a list of articles with headline, source, publication date, and
  original link.
- **FR-015**: Users MUST be able to filter the map by time range, source, and topic, and markers,
  counts, and the legend MUST update to reflect the active filters.
- **FR-016**: Users MUST be able to search for a Hong Kong district by its English or Traditional
  Chinese name and center the map on a matching district.
- **FR-017**: The system MUST refresh map data automatically and MUST display the time of the last
  successful update.
- **FR-018**: The system MUST provide explicit loading, empty, and error states for the map and for
  each filter combination.
- **FR-019**: The system MUST provide a non-visual, keyboard-accessible alternative that lists
  plotted districts and their articles, and all core tasks MUST be completable without using the 3D
  view.
- **FR-020**: Administrators MUST be able to view ingestion status per source, including source type,
  last success time, last error, and article counts.
- **FR-021**: The system MUST retain articles for a configurable retention period, defaulting to 90
  days, and MUST remove content older than the retention period from user-facing views.
- **FR-022**: Every plotted marker MUST be traceable to at least one stored article and MUST link
  users to that article's original source.
- **FR-023**: When district resolution fails or is unavailable, the system MUST queue the mention for
  retry and MUST NOT plot a guessed district.
- **FR-024**: The system MUST isolate source failures so that one failing source does not prevent
  collection or display of content from healthy sources.
- **FR-025**: The system MUST respect source access rules and rate limits, and MUST identify itself
  when collecting content.
- **FR-026**: The system MUST show users that districts are inferred from article text and MUST
  provide a way to report an incorrect or ambiguous district.
- **FR-027**: The system MUST extract locations from Traditional Chinese and English articles and
  MUST exclude articles in other languages from extraction while retaining them for administrator
  visibility.

### Key Entities *(include if data involved)*

- **News Source**: A configured Hong Kong publisher. Key attributes: display name, source type
  (structured feed, API, or web page), topic, refresh interval, active state, last success time,
  last error.
- **Article**: A collected Hong Kong news story. Key attributes: headline, body text, source,
  publication time, canonical link, collection time, language, Hong Kong relevance status,
  deduplication status.
- **Location Mention**: A Hong Kong place reference found in an article. Key attributes: surface
  text, language, position in the article, confidence score, resolution status, link to the article.
- **Hong Kong District**: One of the 18 official districts. Key attributes: canonical English name,
  canonical Traditional Chinese name, recognized aliases, representative location, parent region.
- **Marker**: A user-facing aggregate for a district. Key attributes: district, contributing article
  set, article count, most recent publication time, dominant topic.
- **Ingestion Run**: One collection attempt for a source. Key attributes: source, source type, start
  and end time, articles found, articles accepted, duplicates removed, errors.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 95% of collected Hong Kong articles that mention a recognizable district or
  landmark produce at least one plotted district.
- **SC-002**: At least 90% of plotted districts are correct on a labeled evaluation sample, and fewer
  than 5% of plotted markers come from non-geographic homographs.
- **SC-003**: The map becomes interactive within 3 seconds on a typical broadband connection and
  maintains smooth interaction (at least 30 frames per second) while rotating or zooming with all 18
  districts populated and 1,000 articles loaded on a mid-range device.
- **SC-004**: For 95% of healthy sources, newly published Hong Kong articles appear on the map within
  twice the configured refresh interval.
- **SC-005**: At least 90% of first-time users can find the articles associated with a named Hong Kong
  district in under 30 seconds without assistance.
- **SC-006**: No plotted marker is produced from a failed district resolution; zero markers use
  invented or approximate fallback locations.
- **SC-007**: 100% of plotted markers expose at least one link to an original source article.
- **SC-008**: All core tasks (find a district, view its articles, apply filters, reset filters) are
  completable by keyboard and through the non-visual list alternative, meeting WCAG 2.2 AA.
- **SC-009**: A single failing source reduces successful collection from other sources by 0%.
- **SC-010**: An administrator can add a valid Hong Kong source and see its first articles plotted
  within one refresh cycle.
- **SC-011**: At least 90% of configured sources are collected through structured feeds or APIs, with
  page-based collection used only for sources that offer neither.
- **SC-012**: District-assignment accuracy on labeled samples is at least 85% for each supported
  language, Traditional Chinese and English.

## Assumptions

- **Geographic scope**: The first release is Hong Kong-only. Articles from configured Hong Kong
  sources are eligible, only Hong Kong districts are plotted, and the map opens on Hong Kong.
- **Source scope**: Sources are a curated list of Hong Kong news outlets. RSS or API access is
  preferred; web-page collection is a fallback for outlets that offer neither. Open-ended web
  crawling is out of scope.
- **Relevance**: A story is retained when it references at least one Hong Kong district or Hong Kong
  place; stories with no Hong Kong reference are discarded.
- **Content access**: Sources are publicly accessible; the system does not bypass paywalls, logins,
  or other access controls.
- **Language**: The first release extracts locations from Traditional Chinese and English. Other
  languages are recorded but not extracted.
- **Visualization**: The 3D map is a web-based globe or terrain view whose default camera is focused
  on Hong Kong and whose markers are extruded or elevated.
- **Refresh cadence**: The default refresh interval is 15 minutes and is configurable per source.
- **Location precision**: Locations resolve to the 18 official Hong Kong districts. Landmarks and
  buildings map to their containing district; street-level or building-level plotting is out of
  scope.
- **Audience**: Map viewers are anonymous and need no account. Administrative source management is
  restricted to authorized operators.
- **Retention**: Articles and derived locations are retained for 90 days by default, configurable by
  an administrator.
- **External place data**: The system depends on an authoritative Hong Kong district and place
  dataset with caching; related usage costs are assumed acceptable.
- **Copyright**: Only headlines, short excerpts, and links to original articles are displayed.
- **Marker density**: Because plotting is limited to 18 districts, aggregation is not required for
  the first release.
- **Personalization**: User accounts, saved views, and personalized feeds are out of scope for the
  first release.
- **Technology stack**: The application stack is not yet defined; stack-specific constraints and
  performance verification remain open per the project constitution.
