// Every page as finished HTML. Only the start page needs JavaScript in the browser.

import { StrictMode, type ReactNode } from "react";
import { renderToString } from "react-dom/server";
import { Home } from "./pages/Home";
import { NotFound } from "./pages/NotFound";
import { Privacy } from "./pages/Privacy";

export interface Page {
  file: string;
  /** Public address, missing for pages that should not be found by search engines. */
  path?: string;
  title: string;
  description: string;
  html: string;
  interactive: boolean;
}

const html = (page: ReactNode) => renderToString(<StrictMode>{page}</StrictMode>);

export const pages: Page[] = [
  {
    file: "index.html",
    path: "/",
    title: "BeneHack and BeneComic: two free headline fonts",
    description:
      "Two free headline fonts: BeneHack with straight cuts instead of curves, BeneComic as if drawn with a thick pen. Try your own text and download them.",
    html: html(<Home />),
    interactive: true,
  },
  {
    file: "privacy.html",
    path: "/privacy",
    title: "Privacy | Bene Fonts",
    description: "Which data this website processes, in English and German.",
    html: html(<Privacy />),
    interactive: false,
  },
  {
    file: "404.html",
    title: "Page not found | Bene Fonts",
    description: "This page does not exist.",
    html: html(<NotFound />),
    interactive: false,
  },
];
