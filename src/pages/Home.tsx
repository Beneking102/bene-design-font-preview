import { useState } from "react";
import { Characters } from "@/components/Characters";
import { CopyButton } from "@/components/CopyButton";
import { Drawing } from "@/components/Drawing";
import { External, SiteFrame } from "@/components/SiteFrame";
import { Stage } from "@/components/Stage";
import { CHARACTERS, FONTS, kilobytes, snippet, VERSION, type FontId, type Look } from "@/lib/fonts";
import { LICENSE_URL } from "@/lib/site";
import { useFont } from "@/lib/useFont";

export function Home() {
  const [fontId, setFont] = useFont();
  const [looks, setLooks] = useState<Record<FontId, Look>>({ hack: FONTS.hack.looks[0], comic: FONTS.comic.looks[0] });
  const font = FONTS[fontId];
  const look = looks[fontId];
  const code = snippet(font, look);

  return (
    <SiteFrame>
      <div className="flex flex-wrap items-end justify-between gap-x-14 gap-y-4 pt-4 pb-8 sm:pt-8">
        <h1 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">Two free headline fonts</h1>
        <p className="max-w-xl text-lg leading-relaxed text-soft max-sm:min-h-36">{font.summary}</p>
      </div>
      <Stage font={font} look={look} onFont={setFont} onLook={(next) => setLooks({ ...looks, [fontId]: next })} />

      <section className="pt-24 sm:pt-36"><Drawing font={font} /></section>

      <section id="characters" className="pt-24 sm:pt-36">
        <h2 className="font-show text-4xl leading-tight sm:text-6xl">{CHARACTERS.length} characters</h2>
        <p className="mt-5 max-w-2xl text-lg leading-relaxed text-soft">
          Enough for German, English, French, Spanish, Polish, Czech, Hungarian, Romanian, Turkish, the Nordic and the Baltic languages. Arrows, a star
          and a check mark are included.
        </p>
        <Characters font={font} />
      </section>

      <section id="download" className="grid grid-cols-1 gap-x-14 gap-y-10 pt-24 sm:pt-36 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)]">
        <div>
          <h2 className="font-show text-4xl leading-tight sm:text-6xl">Take it with you</h2>
          <p className="mt-5 max-w-xl text-lg leading-relaxed text-soft">
            The archive contains {font.name} for websites (WOFF2, {kilobytes(font.woff2)}), for your computer (TTF) and the license.
          </p>
          <p className="mt-7 flex flex-wrap gap-3">
            <a href={`/fonts/${font.name}.zip`} download className="action action-main">Download {font.name}</a>
          </p>
          <ul className="mt-9 max-w-xl space-y-3 leading-relaxed text-soft">
            <li>Free for private and commercial work under the <External href={LICENSE_URL}>SIL Open Font License 1.1</External>. Only selling the font files on their own is not allowed.</li>
            <li>Best from about 24 pixels. For longer text, choose a calmer font.</li>
            <li>{font.kerning.toLocaleString("en")} kerning pairs keep combinations such as AV and To together.</li>
            <li>This is version {VERSION.replace(/0+$/, "0")}. Both fonts were drawn anew for it.</li>
          </ul>
        </div>
        <div className="panel relative min-w-0 self-start rounded-3xl">
          <div className="flex items-center justify-between gap-4 pt-4 pr-4 pl-6">
            <h3 className="font-semibold">The headline above as CSS</h3>
            <CopyButton text={code} />
          </div>
          <pre tabIndex={0} aria-label="CSS code" className="overflow-x-auto px-6 pt-3 pb-6 font-mono text-[0.8125rem] leading-7"><code>{code}</code></pre>
        </div>
      </section>
    </SiteFrame>
  );
}
