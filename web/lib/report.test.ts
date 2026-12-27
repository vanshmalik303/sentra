import { expect, test } from "vitest";
import { getScoreLabel } from "./report";

test("turns a score into words", () => {
  expect(getScoreLabel(100)).toBe("Good");
  expect(getScoreLabel(80)).toBe("Good");
  expect(getScoreLabel(79)).toBe("Needs work");
  expect(getScoreLabel(50)).toBe("Needs work");
  expect(getScoreLabel(49)).toBe("Poor");
  expect(getScoreLabel(0)).toBe("Poor");
});
