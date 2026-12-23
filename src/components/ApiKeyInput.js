import React from "react";
import { saveApiKey, clearApiKey } from "../utils/storage.js";

const h = React.createElement;

export default function ApiKeyInput({ apiKey, onSave, onClear }) {
  const [draft, setDraft] = React.useState(apiKey || "");
  const [saved, setSaved] = React.useState(!!apiKey);

  function handleSave() {
    if (!draft.trim()) return;
    saveApiKey(draft.trim());
    setSaved(true);
    onSave(draft.trim());
  }

  function handleClear() {
    clearApiKey();
    setDraft("");
    setSaved(false);
    onClear();
  }

  return h(
    "section",
    {
      className:
        "space-y-6 rounded-3xl border border-slate-200 bg-white/90 p-8 shadow-lg backdrop-blur",
    },
    h("h3", { className: "text-xl font-semibold text-slate-800" }, "Settings"),

    h(
      "div",
      { className: "rounded-2xl border border-slate-200 bg-slate-50 p-6 space-y-4" },
      h("p", { className: "text-sm font-semibold text-slate-700" }, "Gemini API Key"),
      h(
        "p",
        { className: "text-xs text-slate-500" },
        "Your key stays in this tab's memory and is sent only to the Gemini API. Reloading the page clears it. ",
        h(
          "a",
          {
            href: "https://aistudio.google.com/app/apikey",
            target: "_blank",
            rel: "noopener noreferrer",
            className: "text-primary underline",
          },
          "Get a free key at aistudio.google.com"
        ),
        "."
      ),

      saved
        ? h(
            "div",
            { className: "flex items-center gap-3" },
            h(
              "div",
              { className: "flex items-center gap-2 text-accent font-medium text-sm" },
              h("span", null, "✓"),
              h("span", null, "API key saved")
            ),
            h(
              "button",
              {
                type: "button",
                onClick: handleClear,
                className:
                  "ml-auto text-xs text-slate-500 hover:text-red-500 underline transition-colors",
              },
              "Clear key"
            )
          )
        : h(
            "div",
            { className: "space-y-3" },
            h("input", {
              type: "password",
              value: draft,
              onChange: (e) => setDraft(e.target.value),
              onKeyDown: (e) => e.key === "Enter" && handleSave(),
              placeholder: "AIza...",
              className:
                "w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/40",
            }),
            h(
              "div",
              { className: "flex items-center justify-end" },
              h(
                "button",
                {
                  type: "button",
                  onClick: handleSave,
                  disabled: !draft.trim(),
                  className:
                    "inline-flex items-center rounded-full bg-primary px-4 py-2 text-xs font-semibold text-white shadow-sm transition disabled:opacity-60 hover:bg-primary/90",
                },
                "Save key"
              )
            )
          )
    )
  );
}
