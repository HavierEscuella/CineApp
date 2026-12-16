import type { ReactNode } from "react";

import type { MediaCard } from "../api/types";
import { PosterCard } from "./PosterCard";

interface Props {
  title: string;
  items: MediaCard[];
  action?: ReactNode;
}

/** A titled horizontal shelf of posters. */
export function PosterRow({ title, items, action }: Props) {
  if (items.length === 0) return null;
  return (
    <section className="shelf" aria-label={title}>
      <div className="row shelf__head">
        <h2>{title}</h2>
        {action}
      </div>
      <div className="shelf__items">
        {items.map((media) => (
          <PosterCard key={media.id} media={media} />
        ))}
      </div>
    </section>
  );
}
