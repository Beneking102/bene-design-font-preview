import data from "../data/fonts.json" with { type: "json" };

export type FontId = "hack" | "comic";

interface Drawings {
  /** SVG paths, 750 units from the top to the baseline */
  B: string;
  source: string;
  [glyph: string]: string;
}

export interface Look {
  id: string;
  label: string;
  /** Declarations as they stand in src/styles.css, the tests compare both */
  css: Array<[property: string, value: string]>;
}

export interface Font {
  id: FontId;
  name: "BeneHack" | "BeneComic";
  /** Sizes in bytes */
  woff2: number;
  kerning: number;
  drawings: Drawings;
  example: string;
  summary: string;
  looks: [Look, ...Look[]];
}

export const VERSION = data.version;
export const CHARACTERS = Array.from(data.characters);

export const FONTS: Record<FontId, Font> = {
  hack: {
    ...data.BeneHack,
    id: "hack",
    name: "BeneHack",
    example: "Access denied",
    summary: "Narrow, slanted and without a single curve. Made for security tools, dashboards and everything that should look like a terminal at night.",
    looks: [
      { id: "shadow", label: "Shadow", css: [["color", "#ff2f50"], ["text-shadow", "0.035em 0.035em 0 #6d1029"]] },
      { id: "glow", label: "Glow", css: [["color", "#7dffc0"], ["text-shadow", "0 0 0.1em rgb(0 255 136 / 0.6), 0 0 0.45em rgb(0 255 136 / 0.45)"]] },
      { id: "outline", label: "Outline", css: [["color", "transparent"], ["-webkit-text-stroke", "0.02em #2fe3ff"]] },
    ],
  },
  comic: {
    ...data.BeneComic,
    id: "comic",
    name: "BeneComic",
    example: "Kaboom!",
    summary: "Heavy, round and never quite straight. Made for headlines that may have fun: landing pages, stickers, posters and loud buttons.",
    looks: [
      {
        id: "pop",
        label: "Pop",
        css: [["color", "#fff"], ["-webkit-text-stroke", "0.09em #251145"], ["paint-order", "stroke fill"], ["text-shadow", "0.05em 0.06em 0 #251145"]],
      },
      { id: "sunset", label: "Sunset", css: [["color", "transparent"], ["background", "linear-gradient(in oklab #e0245e, #7a1fa2) text"]] },
      { id: "ink", label: "Ink", css: [["color", "#251145"]] },
    ],
  },
};

export const snippet = (font: Font, look: Look) => `@font-face {
  font-family: "${font.name}";
  src: url("/fonts/${font.name}.woff2") format("woff2");
  font-display: swap;
}

.headline {
  font-family: "${font.name}", sans-serif;
${look.css.map(([property, value]) => `  ${property}: ${value};`).join("\n")}
}`;

export type Group = "Letters" | "Accents" | "Numbers" | "Punctuation" | "Symbols";

export function groupOf(character: string): Group {
  if (/[A-Za-z]/.test(character)) return "Letters";
  if (/\p{L}/u.test(character) && !/[ªºµΩℓﬁﬂ]/.test(character)) return "Accents";
  if (/\p{N}/u.test(character)) return "Numbers";
  if (/\p{P}/u.test(character)) return "Punctuation";
  return "Symbols";
}

export const GROUPS: Array<{ name: Group; characters: string[] }> = (["Letters", "Numbers", "Accents", "Punctuation", "Symbols"] as const).map((name) => ({
  name,
  characters: CHARACTERS.filter((character) => groupOf(character) === name),
}));

export const kilobytes = (bytes: number) => `${Math.round(bytes / 1024)}\u00a0KB`;
export const codePoint = (character: string) => `U+${character.codePointAt(0)!.toString(16).toUpperCase().padStart(4, "0")}`;
