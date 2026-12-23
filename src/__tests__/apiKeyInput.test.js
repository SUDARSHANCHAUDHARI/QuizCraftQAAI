import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import { loadApiKey, saveApiKey, clearApiKey } from "../utils/storage.js";

const KEY = "quizcraftqa_ai_gemini_key";
const REMEMBER = "quizcraftqa_ai_remember";

function fakeStorage() {
  const items = new Map();
  return {
    getItem: (name) => items.get(name) ?? null,
    setItem: (name, value) => items.set(name, String(value)),
    removeItem: (name) => items.delete(name),
    get length() {
      return items.size;
    },
  };
}

beforeEach(() => {
  vi.stubGlobal("localStorage", fakeStorage());
  vi.stubGlobal("sessionStorage", fakeStorage());
  clearApiKey();
});

afterEach(() => vi.unstubAllGlobals());

describe("API key storage", () => {
  it("returns an empty string when no key was saved", () => {
    expect(loadApiKey()).toBe("");
  });

  it("returns the saved key", () => {
    saveApiKey("my-key");
    expect(loadApiKey()).toBe("my-key");
  });

  it("never writes the key to browser storage", () => {
    saveApiKey("my-key");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("forgets the key when cleared", () => {
    saveApiKey("my-key");
    clearApiKey();
    expect(loadApiKey()).toBe("");
  });

  it("deletes a key saved by an older version and does not reuse it", () => {
    localStorage.setItem(KEY, "old-key");
    localStorage.setItem(REMEMBER, "true");
    sessionStorage.setItem(KEY, "old-session-key");
    expect(loadApiKey()).toBe("");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("still works when browser storage is blocked", () => {
    vi.stubGlobal("localStorage", undefined);
    vi.stubGlobal("sessionStorage", undefined);
    saveApiKey("my-key");
    expect(loadApiKey()).toBe("my-key");
  });
});
