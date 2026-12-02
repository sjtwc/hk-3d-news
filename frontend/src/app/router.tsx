import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { Skeleton } from "../components/ui";

const MapPage = lazy(() =>
  import("../features/map/MapPage").then((module) => ({ default: module.MapPage })),
);
const DistrictListPage = lazy(() =>
  import("../features/district-list/DistrictListPage").then((module) => ({
    default: module.DistrictListPage,
  })),
);
const AdminPage = lazy(() =>
  import("../features/sources-admin/AdminPage").then((module) => ({
    default: module.AdminPage,
  })),
);

function PageFallback() {
  return (
    <main className="list-page" aria-busy="true">
      <Skeleton lines={8} />
    </main>
  );
}

export function AppRoutes() {
  return (
    <Suspense fallback={<PageFallback />}>
      <Routes>
        <Route path="/" element={<MapPage />} />
        <Route path="/list" element={<DistrictListPage />} />
        <Route path="/admin" element={<AdminPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
