import { useEffect, useRef } from "react";
import maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { Marker } from "../../lib/api/types";
import { createDistrictMarkerLayer, type MarkerLayerHandle } from "./DistrictMarkerLayer";

const MAP_STYLE =
  import.meta.env.VITE_MAP_STYLE_URL ?? "https://tiles.openfreemap.org/styles/bright";

export function NewsMap({
  markers,
  onSelect,
}: {
  markers: Marker[];
  onSelect: (code: string) => void;
}) {
  const container = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const layerRef = useRef<MarkerLayerHandle | null>(null);
  const onSelectRef = useRef(onSelect);
  onSelectRef.current = onSelect;

  useEffect(() => {
    if (!container.current) return;
    const map = new maplibregl.Map({
      container: container.current,
      style: MAP_STYLE,
      center: [114.17, 22.32],
      zoom: 10.4,
      pitch: 52,
      bearing: -14,
      maxPitch: 70,
      minZoom: 9,
      maxZoom: 18,
      attributionControl: { compact: true },
    });
    mapRef.current = map;
    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");
    map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");
    map.on("load", () => {
      const handle = createDistrictMarkerLayer([], (code) => onSelectRef.current(code));
      layerRef.current = handle;
      map.addLayer(handle.layer);
      handle.update(markers);
    });
    map.on("click", (event) => {
      const code = layerRef.current?.pick(event.point);
      if (code) onSelectRef.current(code);
    });
    return () => {
      layerRef.current = null;
      map.remove();
      mapRef.current = null;
    };
    // Map initialization is intentionally one-shot; marker updates are handled below.
  }, []);

  useEffect(() => {
    layerRef.current?.update(markers);
  }, [markers]);

  return (
    <div
      ref={container}
      className="map-canvas"
      role="region"
      aria-label="Interactive 3D map of Hong Kong news by district"
    >
      <span className="sr-only">
        Use the district list view for a keyboard-accessible alternative to the 3D map.
      </span>
    </div>
  );
}
