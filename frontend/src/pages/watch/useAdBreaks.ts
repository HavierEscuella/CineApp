import { useEffect, useRef, useState, type RefObject } from "react";

import type { AdBreak } from "../../api/types";

const TICK_MS = 1000;

export interface ActiveAd {
  remainingSec: number;
}

/**
 * Plays ad breaks of the FREE plan: the video pauses at each break, an overlay counts down,
 * then playback continues. Breaks before the resume point are skipped.
 */
export function useAdBreaks(
  video: RefObject<HTMLVideoElement>,
  breaks: AdBreak[],
  resumeFromSec: number,
): ActiveAd | null {
  const [active, setActive] = useState<ActiveAd | null>(null);
  const shown = useRef<Set<number>>(new Set());

  useEffect(() => {
    shown.current = new Set(
      breaks.filter((item) => item.at_sec < resumeFromSec).map((b) => b.at_sec),
    );
    const element = video.current;
    if (!element) return;

    const startBreak = (adBreak: AdBreak) => {
      shown.current.add(adBreak.at_sec);
      element.pause();
      setActive({ remainingSec: adBreak.length_sec });
    };
    const check = () => {
      const due = breaks.find(
        (item) => !shown.current.has(item.at_sec) && element.currentTime >= item.at_sec,
      );
      if (due) startBreak(due);
    };
    element.addEventListener("timeupdate", check);
    element.addEventListener("play", check);
    return () => {
      element.removeEventListener("timeupdate", check);
      element.removeEventListener("play", check);
    };
  }, [video, breaks, resumeFromSec]);

  useEffect(() => {
    if (!active) return;
    if (active.remainingSec <= 0) {
      setActive(null);
      void video.current?.play().catch(() => undefined);
      return;
    }
    const timer = setTimeout(() => setActive({ remainingSec: active.remainingSec - 1 }), TICK_MS);
    return () => clearTimeout(timer);
  }, [active, video]);

  return active;
}
