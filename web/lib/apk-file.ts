const ONE_KB = 1024;
const ONE_MB = 1024 * ONE_KB;
export const MAX_SIZE = 50 * ONE_MB;

// Returns a message to show the user, or null when the file is fine.
// This is only a quick check. The backend must check the file again.
export function getFileProblem(file: File) {
  if (!file.name.toLowerCase().endsWith(".apk")) {
    return "This is not an APK file. Please choose a file that ends in .apk.";
  }
  if (file.size === 0) {
    return "This file is empty. Please choose another one.";
  }
  if (file.size > MAX_SIZE) {
    return `This file is ${showFileSize(file.size)}. The limit is 50 MB.`;
  }
  return null;
}

export function showFileSize(bytes: number) {
  if (bytes < ONE_MB) {
    return `${Math.ceil(bytes / ONE_KB)} KB`;
  }
  // Rounding up means a file just over the limit never shows as "50 MB".
  return `${Math.ceil((bytes / ONE_MB) * 10) / 10} MB`;
}
