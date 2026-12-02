import { describe, expect, it } from "vitest";
import {
  applyPreset,
  parseFilters,
  presetRange,
  serializeFilters,
  toggleValue,
} from "../filterState";

describe("filter state", () => {
  it("defaults to the last 7 days", () => {
    const now = new Date("2026-12-03T12:00:00Z");
    const filters = parseFilters(new URLSearchParams(), now);
    expect(filters.preset).toBe("7d");
    expect(filters.from).toBe("2026-11-26T12:00:00.000Z");
    expect(filters.to).toBe("2026-12-03T12:00:00.000Z");
  });

  it("round-trips sources, topics, and search", () => {
    const params = serializeFilters({
      sourceIds: ["a", "b"],
      topics: ["transport"],
      district: "HK-CW",
      q: "central",
      preset: "custom",
      from: "2026-12-01T00:00:00Z",
    });
    const filters = parseFilters(params);
    expect(filters.sourceIds).toEqual(["a", "b"]);
    expect(filters.topics).toEqual(["transport"]);
    expect(filters.district).toBe("HK-CW");
    expect(filters.q).toBe("central");
  });

  it("applies presets without dropping other filters", () => {
    const filters = applyPreset(
      { ...parseFilters(new URLSearchParams()), sourceIds: ["a"], topics: [] },
      "24h",
      new Date("2026-12-03T12:00:00Z"),
    );
    expect(filters.preset).toBe("24h");
    expect(filters.sourceIds).toEqual(["a"]);
    expect(filters.from).toBe("2026-12-02T12:00:00.000Z");
  });

  it("computes an empty range for all time", () => {
    expect(presetRange("all")).toEqual({});
  });

  it("toggles values without duplicates", () => {
    expect(toggleValue(["a"], "b")).toEqual(["a", "b"]);
    expect(toggleValue(["a", "b"], "a")).toEqual(["b"]);
  });
});
