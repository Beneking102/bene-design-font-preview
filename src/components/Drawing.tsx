import { FONTS, type Font } from "@/lib/fonts";

/** Shows with the real outlines how each font was made from Poppins. */
export function Drawing({ font }: { font: Font }) {
  if (font.id === "hack") {
    const { S, source } = FONTS.hack.drawings;
    return (
      <figure className="grid items-center gap-x-14 gap-y-8 sm:grid-cols-[minmax(0,20rem)_1fr]">
        <svg viewBox="-20 0 520 780" className="mx-auto w-52 overflow-visible sm:w-full" role="img" aria-label="The letter S of BeneHack with the round S of Poppins drawn over it">
          <path d={S} className="fill-accent" />
          <path d={source} className="fill-none stroke-text stroke-[4] [stroke-dasharray:14_10]" />
        </svg>
        <figcaption>
          <h2 className="font-show text-4xl leading-tight sm:text-6xl">Curves become cuts</h2>
          <p className="mt-5 max-w-xl text-lg leading-relaxed text-soft">
            The dashed line is the original letter from Poppins. A script finds every bend and replaces it with straight cuts that touch the curve, so
            the weight of the letter stays even. The zero gets a slash, because 0 and O should not be mixed up in a hash.
          </p>
        </figcaption>
      </figure>
    );
  }
  const { B, "B.alt1": second, "B.alt2": third } = FONTS.comic.drawings;
  return (
    <figure className="grid items-center gap-x-14 gap-y-8 md:grid-cols-[minmax(0,28rem)_1fr]">
      <svg viewBox="0 0 2010 790" className="w-full overflow-visible" role="img" aria-label="Three slightly different drawings of the letter B in BeneComic">
        {[B, second, third].map((path, index) => <path key={index} d={path} transform={`translate(${index * 680})`} className="fill-accent" />)}
      </svg>
      <figcaption>
        <h2 className="font-show text-4xl leading-tight sm:text-6xl">No letter twice in a row</h2>
        <p className="mt-5 max-w-xl text-lg leading-relaxed text-soft">
          Each letter and each number was drawn three times, with a different tilt and bent lines. The font changes between them while you type, so
          BOOOM looks like it came from a pen and not from a stamp.
        </p>
      </figcaption>
    </figure>
  );
}
