import { useLayoutEffect, useRef, useState } from "react";
import type { Font, FontId, Look } from "@/lib/fonts";
import { FONTS } from "@/lib/fonts";

const useBrowserLayoutEffect = typeof window === "undefined" ? () => {} : useLayoutEffect;

/** A headline you can type into. The letters always fill the width. */
export function Stage({ font, look, onFont, onLook }: { font: Font; look: Look; onFont: (font: FontId) => void; onLook: (look: Look) => void }) {
  const [typed, setTyped] = useState<string>();
  const text = typed ?? font.example;
  const stage = useRef<HTMLDivElement>(null);
  const measure = useRef<HTMLSpanElement>(null);

  useBrowserLayoutEffect(() => {
    const box = stage.current;
    const probe = measure.current;
    if (!box || !probe) return;
    const fit = () => {
      // The probe is set in 100px, 6 % stay free for shadows and slanted ends
      const size = Math.min((box.clientWidth * 94) / Math.max(probe.offsetWidth, 1), box.clientHeight * 0.74);
      box.style.setProperty("--fit", `${size.toFixed(1)}px`);
    };
    fit();
    const observer = new ResizeObserver(fit);
    observer.observe(box);
    observer.observe(probe);
    return () => observer.disconnect();
  }, []);

  return (
    <div>
      <div className="flex flex-wrap items-center gap-x-8 gap-y-3">
        <div role="group" aria-label="Font" className="switch relative grid grid-cols-2 rounded-2xl p-1.5">
          {Object.values(FONTS).map((item) => (
            <button key={item.id} type="button" aria-pressed={item.id === font.id} onClick={() => onFont(item.id)}
              className={`relative min-h-11 rounded-xl px-5 text-xl transition-colors duration-500 sm:px-7 sm:text-2xl ${item.id === "hack" ? "font-hack" : "font-comic"} ${item.id === font.id ? "text-onaccent" : "text-soft hover:text-text"}`}>
              {item.name}
            </button>
          ))}
        </div>
        <div role="group" aria-label="Look" className="flex gap-1">
          {font.looks.map((item) => (
            <button key={item.id} type="button" aria-pressed={item.id === look.id} onClick={() => onLook(item)}
              className={`min-h-11 rounded-xl px-4 transition-colors ${item.id === look.id ? "bg-accent/16 text-text" : "text-soft hover:text-text"}`}>
              {item.label}
            </button>
          ))}
        </div>
      </div>

      <div ref={stage} className="stage relative mt-4 h-[clamp(8rem,25vw,19rem)]">
        <div aria-hidden="true" className="invisible absolute inset-0 overflow-hidden">
          <span ref={measure} className="stage-font absolute top-0 left-0 text-[100px] whitespace-pre">{text}</span>
        </div>
        <span aria-hidden="true" key={font.id} className="stage-font stage-text pointer-events-none absolute inset-0 flex items-center justify-center whitespace-pre">
          <span className={`look-${look.id} stage-in`}>{text}</span>
        </span>
        <input
          value={text}
          onChange={(event) => setTyped(event.target.value)}
          onFocus={(event) => event.target.select()}
          maxLength={40}
          spellCheck={false}
          autoComplete="off"
          aria-label={`Your text in ${font.name}`}
          className="stage-font stage-text absolute inset-0 w-full bg-transparent text-center text-transparent caret-accent"
        />
      </div>
      <p className="text-center text-soft">Click the headline and type your own text.</p>
    </div>
  );
}
