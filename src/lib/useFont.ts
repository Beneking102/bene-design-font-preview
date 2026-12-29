import { useEffect, useState } from "react";
import type { FontId } from "@/lib/fonts";

/** The chosen font colours the whole page. `/#comic` opens it with BeneComic. */
export function useFont(): [FontId, (font: FontId) => void] {
  const [font, setFont] = useState<FontId>("hack");

  useEffect(() => {
    const read = () => {
      if (location.hash === "#comic" || location.hash === "#hack") setFont(location.hash === "#comic" ? "comic" : "hack");
    };
    read();
    addEventListener("hashchange", read);
    return () => removeEventListener("hashchange", read);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.font = font;
  }, [font]);

  return [font, (next) => {
    setFont(next);
    history.replaceState(null, "", `#${next}`);
  }];
}
