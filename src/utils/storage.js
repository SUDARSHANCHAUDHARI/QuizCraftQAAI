// The key is kept in memory only. This app shares the github.io origin with
// other project sites, and any of them can read localStorage and sessionStorage.
const LEGACY_KEYS = ["quizcraftqa_ai_gemini_key", "quizcraftqa_ai_remember"];

let apiKey = "";

function removeLegacyKeys() {
  for (const store of ["localStorage", "sessionStorage"]) {
    try {
      for (const name of LEGACY_KEYS) globalThis[store].removeItem(name);
    } catch {
      // Storage is blocked or unavailable, so there is nothing to remove.
    }
  }
}

export function loadApiKey() {
  // Older versions saved the key in browser storage. Delete what they left behind.
  removeLegacyKeys();
  return apiKey;
}

export function saveApiKey(key) {
  apiKey = key;
}

export function clearApiKey() {
  apiKey = "";
  removeLegacyKeys();
}
