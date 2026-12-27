import { expect, test } from "vitest";
import { getFileProblem, showFileSize } from "./apk-file";

const ONE_MB = 1024 * 1024;

function makeFile(name: string, size: number) {
  return new File([new Uint8Array(size)], name);
}

test("accepts a normal APK", () => {
  expect(getFileProblem(makeFile("app.apk", 100))).toBe(null);
  expect(getFileProblem(makeFile("APP.APK", 100))).toBe(null);
});

test("refuses other files", () => {
  expect(getFileProblem(makeFile("photo.jpg", 100))).toContain("not an APK");
  expect(getFileProblem(makeFile("app.apk.zip", 100))).toContain("not an APK");
});

test("refuses an empty file", () => {
  expect(getFileProblem(makeFile("app.apk", 0))).toContain("empty");
});

test("allows exactly 50 MB and nothing bigger", () => {
  expect(getFileProblem(makeFile("app.apk", 50 * ONE_MB))).toBe(null);
  expect(getFileProblem(makeFile("app.apk", 50 * ONE_MB + 1))).toContain("50.1 MB");
});

test("shows file sizes people can read", () => {
  expect(showFileSize(100)).toBe("1 KB");
  expect(showFileSize(24.5 * ONE_MB)).toBe("24.5 MB");
});
