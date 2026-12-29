import { FONTS } from "@/lib/fonts";

/** The B of both fonts, the page shows the one of the chosen font. */
export function LogoMark({ className = "size-9" }: { className?: string }) {
  return (
    <svg viewBox="-20 0 600 760" className={className} aria-hidden="true">
      <path className="only-hack fill-accent" d={FONTS.hack.drawings.B} />
      <path className="only-comic fill-accent" d={FONTS.comic.drawings.B} transform="translate(-40)" />
    </svg>
  );
}
