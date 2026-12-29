import { useState } from "react";
import { codePoint, GROUPS, type Font, type Group } from "@/lib/fonts";

export function Characters({ font }: { font: Font }) {
  const [group, setGroup] = useState<Group>("Letters");
  const [chosen, setChosen] = useState("g");
  const characters = GROUPS.find(({ name }) => name === group)!.characters;

  return (
    <div className="mt-10 grid grid-cols-1 gap-x-12 gap-y-8 lg:grid-cols-[22rem_minmax(0,1fr)]">
      <div className="panel relative grid h-80 place-items-center self-start overflow-hidden rounded-3xl sm:h-96 lg:sticky lg:top-8">
        <span key={`${chosen}${font.id}`} className="font-show glyph-in -mt-14 text-[13rem] leading-none text-accent sm:text-[15rem]">{chosen}</span>
        <p className="absolute right-6 bottom-4 left-6 flex justify-between text-sm text-soft">
          <span>{font.name}</span>
          <span className="font-mono">{codePoint(chosen)}</span>
        </p>
      </div>
      <div className="min-w-0">
        <div role="group" aria-label="Kind of character" className="-ml-3 flex flex-wrap gap-1">
          {GROUPS.map(({ name, characters: all }) => (
            <button key={name} type="button" aria-pressed={name === group}
              onClick={() => { setGroup(name); setChosen(all[0]!); }}
              className={`min-h-11 rounded-xl px-3.5 transition-colors ${name === group ? "bg-accent/16 text-text" : "text-soft hover:text-text"}`}>
              {name} <span className="text-sm text-soft">{all.length}</span>
            </button>
          ))}
        </div>
        <ul className="mt-4 grid grid-cols-[repeat(auto-fill,minmax(3rem,1fr))] gap-1">
          {characters.map((character) => (
            <li key={character}>
              <button type="button" aria-pressed={character === chosen}
                onClick={() => setChosen(character)} onPointerEnter={(event) => event.pointerType === "mouse" && setChosen(character)}
                className={`font-show grid h-13 w-full place-items-center rounded-xl text-2xl transition-colors ${character === chosen ? "bg-accent text-onaccent" : "hover:bg-accent/16"}`}>
                {character}
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
