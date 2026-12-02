import maplibregl from "maplibre-gl";
import * as THREE from "three";
import type { Marker } from "../../lib/api/types";
import { markerColor, markerHeight } from "./markerStyle";

export interface MarkerLayerHandle {
  layer: maplibregl.CustomLayerInterface;
  update(markers: Marker[]): void;
  pick(point: { x: number; y: number }): string | undefined;
}

export function createDistrictMarkerLayer(
  initial: Marker[],
  onSelect: (code: string) => void,
): MarkerLayerHandle {
  let map: maplibregl.Map | undefined;
  let renderer: THREE.WebGLRenderer | undefined;
  const scene = new THREE.Scene();
  const camera = new THREE.Camera();
  let current = initial;
  const pickPoints: Array<{ code: string; lng: number; lat: number }> = [];

  const rebuild = (markers: Marker[]) => {
    current = markers;
    pickPoints.length = 0;
    for (const child of [...scene.children]) {
      if (child.userData.kind === "marker") {
        scene.remove(child);
        if (child instanceof THREE.Mesh) {
          child.geometry.dispose();
          const materials = Array.isArray(child.material) ? child.material : [child.material];
          materials.forEach((material) => material.dispose());
        }
      }
    }
    for (const marker of markers) {
      const height = markerHeight(marker.height_weight);
      const geometry = new THREE.CylinderGeometry(170, 230, height, 6);
      const material = new THREE.MeshStandardMaterial({
        color: markerColor(marker.dominant_topic),
        roughness: 0.42,
        metalness: 0.18,
        transparent: true,
        opacity: 0.94,
      });
      const mesh = new THREE.Mesh(geometry, material);
      const mercator = maplibregl.MercatorCoordinate.fromLngLat(
        [marker.centroid.lon, marker.centroid.lat],
        0,
      );
      const scale = mercator.meterInMercatorCoordinateUnits();
      mesh.position.set(mercator.x, mercator.y, mercator.z + (height * scale) / 2);
      mesh.scale.set(scale, scale, scale);
      mesh.rotation.x = Math.PI / 2;
      mesh.userData = { kind: "marker", code: marker.district_code, onSelect };
      scene.add(mesh);
      pickPoints.push({
        code: marker.district_code,
        lng: marker.centroid.lon,
        lat: marker.centroid.lat,
      });
    }
  };

  const layer: maplibregl.CustomLayerInterface = {
    id: "district-markers",
    type: "custom",
    renderingMode: "3d",
    onAdd(mapInstance, gl) {
      map = mapInstance;
      renderer = new THREE.WebGLRenderer({
        canvas: mapInstance.getCanvas(),
        context: gl as WebGLRenderingContext,
        antialias: true,
      });
      renderer.autoClear = false;
      scene.add(new THREE.AmbientLight(0xffffff, 1.1));
      const light = new THREE.DirectionalLight(0xffffff, 1.8);
      light.position.set(-1, -1, 2);
      scene.add(light);
      rebuild(current);
    },
    render(_gl, args) {
      if (!renderer || !map) return;
      const projection = (
        args as unknown as { defaultProjectionData: { mainMatrix: number[] } }
      ).defaultProjectionData.mainMatrix;
      camera.projectionMatrix.fromArray(projection);
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
      renderer.resetState();
      renderer.render(scene, camera);
      map.triggerRepaint();
    },
    onRemove() {
      renderer?.dispose();
    },
  };

  return {
    layer,
    update(markers) {
      rebuild(markers);
      map?.triggerRepaint();
    },
    pick(point) {
      if (!map) return undefined;
      let best: { code: string; distance: number } | undefined;
      for (const marker of pickPoints) {
        const projected = map.project([marker.lng, marker.lat]);
        const distance = Math.hypot(projected.x - point.x, projected.y - point.y);
        if (distance <= 30 && (!best || distance < best.distance)) {
          best = { code: marker.code, distance };
        }
      }
      return best?.code;
    },
  };
}
