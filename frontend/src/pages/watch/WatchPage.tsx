import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";

import { viewerApi } from "../../api/catalog";
import { ApiError } from "../../api/client";
import type { Progress, Quality } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { Loader } from "../../components/Loader";
import { keys } from "../../queries/keys";
import { Player } from "./Player";

export function WatchPage() {
  const mediaId = Number(useParams().id);
  const [search] = useSearchParams();
  const episodeParam = search.get("episode");
  const episodeId = episodeParam ? Number(episodeParam) : null;
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [next, setNext] = useState<number | null>(null);
  const started = useRef<string>("");
  const start = useMutation({ mutationFn: viewerApi.start });

  const begin = (quality: Quality | null) => {
    setNext(null);
    start.mutate({ media_id: mediaId, episode_id: episodeId, quality });
  };

  useEffect(() => {
    // React StrictMode runs effects twice in development; one playback per title is enough.
    const marker = `${mediaId}:${episodeId}`;
    if (started.current === marker) return;
    started.current = marker;
    begin(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mediaId, episodeId]);

  const handleFinished = (progress: Progress) => {
    setNext(progress.next_episode_id);
    void queryClient.invalidateQueries({ queryKey: keys.history });
    void queryClient.invalidateQueries({ queryKey: keys.media(mediaId) });
    void queryClient.invalidateQueries({ queryKey: keys.notifications });
  };

  if (start.isError) {
    const premiumOnly = start.error instanceof ApiError && start.error.status === 403;
    return (
      <div className="stack">
        <ErrorMessage error={start.error} />
        <div className="row">
          {premiumOnly && (
            <Link className="btn btn--primary" to="/subscription">
              Оформити Преміум
            </Link>
          )}
          <Link className="btn btn--ghost" to={`/media/${mediaId}`}>
            До сторінки фільму
          </Link>
        </div>
      </div>
    );
  }
  if (!start.data) return <Loader />;

  const playback = start.data;
  return (
    <div className="stack">
      <div>
        <h1>{playback.title}</h1>
        {playback.subtitle && <p className="muted">{playback.subtitle}</p>}
      </div>
      <Player
        key={`${playback.view_id}`}
        playback={playback}
        onQualityChange={begin}
        onFinished={handleFinished}
      />
      <div className="row">
        <Link className="btn btn--ghost" to={`/media/${mediaId}`}>
          Про фільм
        </Link>
        {next !== null && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => navigate(`/watch/${mediaId}?episode=${next}`)}
          >
            Наступна серія
          </button>
        )}
      </div>
    </div>
  );
}
