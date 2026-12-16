import { useEffect, useRef } from "react";

import type { Playback, Progress, Quality } from "../../api/types";
import { formatClock, qualityLabel } from "../../utils/media";
import { useAdBreaks } from "./useAdBreaks";
import { useProgressReporter } from "./useProgressReporter";

interface Props {
  playback: Playback;
  onQualityChange: (quality: Quality) => void;
  onFinished: (progress: Progress) => void;
}

export function Player({ playback, onQualityChange, onFinished }: Props) {
  const video = useRef<HTMLVideoElement>(null);
  const ad = useAdBreaks(video, playback.ad_breaks, playback.resume_position_sec);
  useProgressReporter(video, playback.view_id, onFinished);

  useEffect(() => {
    const element = video.current;
    if (!element) return;
    const seekToResume = () => {
      element.currentTime = playback.resume_position_sec;
    };
    element.addEventListener("loadedmetadata", seekToResume, { once: true });
    return () => element.removeEventListener("loadedmetadata", seekToResume);
  }, [playback.url, playback.resume_position_sec]);

  return (
    <div className="player">
      <div className="player__screen">
        <video
          ref={video}
          src={playback.url}
          controls
          autoPlay={playback.ad_breaks.length === 0}
          preload="metadata"
          aria-label={playback.title}
        />
        {ad && (
          <div className="player__ad" role="status">
            <strong>Реклама</strong>
            <span>Відео продовжиться через {ad.remainingSec} с</span>
            <span className="muted">Без реклами — з підпискою Преміум</span>
          </div>
        )}
      </div>
      <div className="row player__bar">
        <label className="field field--compact">
          Якість
          <select
            value={playback.quality}
            onChange={(event) => onQualityChange(event.target.value as Quality)}
          >
            {playback.available_qualities.map((quality) => (
              <option key={quality} value={quality}>
                {qualityLabel(quality)}
              </option>
            ))}
          </select>
        </label>
        <span className="muted">Тривалість: {formatClock(playback.duration_sec)}</span>
      </div>
    </div>
  );
}
