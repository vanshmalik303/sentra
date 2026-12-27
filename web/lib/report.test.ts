import { expect, test } from "vitest";
import { getScoreLabel, showDate } from "./report";

test("turns a score into words", () => {
  expect(getScoreLabel(100)).toBe("Good");
  expect(getScoreLabel(80)).toBe("Good");
  expect(getScoreLabel(79)).toBe("Needs work");
  expect(getScoreLabel(50)).toBe("Needs work");
  expect(getScoreLabel(49)).toBe("Poor");
  expect(getScoreLabel(0)).toBe("Poor");
});

test("shows a date in words", () => {
  expect(showDate("2026-12-27")).toBe("27 December 2026");
});
