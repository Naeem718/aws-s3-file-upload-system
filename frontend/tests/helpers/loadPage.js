// Helper for loading the static index.html into the active jsdom document
// so each test can interact with the real upload UI (file input, button,
// result area) without spinning up a browser.

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

// Resolve the absolute path to this helper file so we can locate index.html
// relative to it regardless of where Vitest is invoked from.
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// index.html lives two levels up from tests/helpers/loadPage.js
// (frontend/tests/helpers/ -> frontend/).
const HTML_PATH = resolve(__dirname, "../../index.html");

/**
 * Load the static index.html into the current jsdom document.
 *
 * Vitest's jsdom environment does NOT execute <script> tags that arrive via
 * document.write or innerHTML, so this helper:
 *   1. Replaces the entire document with the contents of index.html.
 *   2. Iterates over every <script> tag in the loaded HTML and evaluates its
 *      text body via `new Function(...)` so the inline click handler is wired
 *      up against the freshly-loaded DOM.
 *
 * @returns {{
 *   fileInput: HTMLInputElement,
 *   uploadBtn: HTMLButtonElement,
 *   result: HTMLDivElement,
 * }} References to the three elements the tests interact with.
 */
export function loadPage() {
  // Read the static page from disk as UTF-8 text.
  const html = readFileSync(HTML_PATH, "utf8");

  // Replace the whole document with the loaded HTML so #fileInput, #uploadBtn,
  // and #result exist exactly as authored.
  document.open();
  document.write(html);
  document.close();

  // jsdom's document.write does not execute inline <script> blocks the way a
  // real browser would, so manually evaluate each script's text content.
  for (const tag of document.querySelectorAll("script")) {
    // eslint-disable-next-line no-new-func
    new Function(tag.textContent)();
  }

  // Return the three elements every test needs by id.
  return {
    fileInput: document.getElementById("fileInput"),
    uploadBtn: document.getElementById("uploadBtn"),
    result: document.getElementById("result"),
  };
}
