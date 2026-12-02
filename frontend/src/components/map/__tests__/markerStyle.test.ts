import { describe, expect, it } from "vitest";
import { FALLBACK_TOPIC_COLOR, markerColor, markerHeight } from "../markerStyle";

describe("marker style", () => {
  it("maps known topics to their token color", () => {
    expect(markerColor("transport")).toBe("#58c7ff");
    expect(markerColor("TRANSPORT")).toBe("#58c7ff");
  });

  it("falls back for unknown or missing topics", () => {
    expect(markerColor("unknown")).toBe(FALLBACK_TOPIC_COLOR);
    expect(markerColor(null)).toBe(FALLBACK_TOPIC_COLOR);
  });

  it("clamps marker height weight", () => {
    expect(markerHeight(-1)).toBe(700);
    expect(markerHeight(0)).toBe(700);
    expect(markerHeight(1)).toBe(3300);
    expect(markerHeight(2)).toBe(3300);
    expect(markerHeight(Number.NaN)).toBe(700);
  });
});
