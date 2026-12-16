import { useEffect, useRef, type RefObject } from "react";

import { viewerApi } from "../../api/catalog";
import type { Progress } from "../../api/types";

const REPORT_EVERY_MS = 15_000;
const MAX_STEP_SEC = 2;

/**
 * Tells the server where the viewer is: every 15 s while playing, and on pause, end and leaving.
 * Only real playback time counts as "watched", so seeking does not inflate the statistics.
 */
export function useProgressReporter(
  video: RefObject<HTMLVideoElement>,
  viewId: number,
  onFinished: (progress: Progress) => void,
): void {
  const watchedSeconds = useRef(0);
  const lastTime = useRef(0);
  const finishedHandler = useRef(onFinished);
  finishedHandler.current = onFinished;

  useEffect(() => {
    const element = video.current;
    if (!element) return;
    watchedSeconds.current = 0;
    lastTime.current = element.currentTime;

    const report = async (): Promise<Progress | null> => {
      const delta = Math.round(watchedSeconds.current);
      watchedSeconds.current -= delta;
      try {
        return await viewerApi.progress(viewId, {
          position_sec: Math.floor(element.currentTime),
          watched_delta_sec: delta,
        });
      } catch {
        return null; // a missed report is retried by the next one; playback must not stop
      }
    };
    const track = () => {
      const step = element.currentTime - lastTime.current;
      if (step > 0 && step <= MAX_STEP_SEC) watchedSeconds.current += step;
      lastTime.current = element.currentTime;
    };
    const handleEnded = async () => {
      const progress = await report();
      if (progress) finishedHandler.current(progress);
    };
    const timer = setInterval(() => {
      if (!element.paused) void report();
    }, REPORT_EVERY_MS);
    const handlePause = () => void report();

    element.addEventListener("timeupdate", track);
    element.addEventListener("pause", handlePause);
    element.addEventListener("ended", handleEnded);
    return () => {
      clearInterval(timer);
      element.removeEventListener("timeupdate", track);
      element.removeEventListener("pause", handlePause);
      element.removeEventListener("ended", handleEnded);
      void report();
    };
  }, [video, viewId]);
}
