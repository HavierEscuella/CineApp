import { describe, expect, it } from "vitest";

import { formatClock, formatDuration, pluralEpisodes, qualityLabel } from "./media";
import { percent, pluralize } from "./format";

describe("media formatting", () => {
  it("formats durations in hours and minutes", () => {
    expect(formatDuration(45)).toBe("45 хв");
    expect(formatDuration(120)).toBe("2 г");
    expect(formatDuration(132)).toBe("2 г 12 хв");
  });

  it("formats a playback clock", () => {
    expect(formatClock(65)).toBe("1:05");
    expect(formatClock(3725)).toBe("1:02:05");
    expect(formatClock(-5)).toBe("0:00");
  });

  it("shows 2160p as 4K and keeps other qualities", () => {
    expect(qualityLabel("2160p")).toBe("4K");
    expect(qualityLabel("720p")).toBe("720p");
  });

  it("uses Ukrainian plural forms", () => {
    expect(pluralEpisodes(1)).toBe("1 серія");
    expect(pluralEpisodes(3)).toBe("3 серії");
    expect(pluralEpisodes(11)).toBe("11 серій");
    expect(pluralize(21, ["день", "дні", "днів"])).toBe("21 день");
  });

  it("limits percent to 0..100", () => {
    expect(percent(50, 200)).toBe(25);
    expect(percent(5, 0)).toBe(0);
    expect(percent(500, 100)).toBe(100);
  });
});
