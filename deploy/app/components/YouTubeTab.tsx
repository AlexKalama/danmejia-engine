'use client';
import { useCallback, useEffect, useMemo, useState } from 'react';
import type { Piece } from '@/lib/types';
import { api, fmtDur, timeAgo } from './api';
import { useReview, type Hooks } from './review';
import { AppHeader } from './AppHeader';
import { VideoPlayer } from './VideoPlayer';
import { BrandAvatar } from './BrandAvatar';
import { IconComment, IconHeart, IconSend, IconX } from './Icons';

/** YouTube tab: every ready 16:9 long-form, scrollable; custom player (controls below the picture), one plays at a time. */
export function YouTubeTab() {
  const review = useReview();
  const { brand } = review;
  const [pieces, setPieces] = useState<Piece[] | null>(null);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    setPieces(null);
    api.feed('16x9', null, brand).then((r) => setPieces(r.pieces)).catch((e) => setErr(e.message));
  }, [brand]);

  const hooksFor = useCallback((p: Piece): Hooks => {
    let index = -1;
    return {
      removed: () => setPieces((cur) => { if (!cur) return cur; index = cur.findIndex((x) => x.id === p.id); return cur.filter((x) => x.id !== p.id); }),
      restored: (back) => setPieces((cur) => { if (!cur) return cur; const out = cur.filter((x) => x.id !== back.id); out.splice(Math.max(0, Math.min(index < 0 ? 0 : index, out.length)), 0, back); return out; }),
    };
  }, []);
  const cache = useMemo(() => new Map<string, Hooks>(), []);
  const h = (p: Piece) => { if (!cache.has(p.id)) cache.set(p.id, hooksFor(p)); return cache.get(p.id)!; };

  return (
    <div className="page yt">
      <AppHeader title="YouTube" sub={pieces ? `${pieces.length} long-form ready · one plays at a time` : 'Loading…'} />
      {err ? <div className="empty small">Could not load: {err}</div> : !pieces ? <div className="empty small">Loading…</div> : pieces.length === 0 ? (
        <div className="empty small"><p className="big-empty">All caught up.</p><p>No long-form waiting{brand !== 'all' ? ' for this account' : ''}.</p></div>
      ) : (
        <div className="yt-feed">
          {pieces.map((p) => (
            <article key={p.id} className="ytc">
              <VideoPlayer src={p.video_url} poster={p.thumb_url} duration={p.duration_s} />
              <div className="ytc-body">
                <div className="ytc-head">
                  <BrandAvatar brand={p.brand} size={36} ring />
                  <div className="ytc-titles">
                    <h3>{p.title || p.hook || 'Untitled'}</h3>
                    <span className="muted">{p.source_title} · {fmtDur(p.duration_s)} · {p.recipe} · {timeAgo(p.created_at)}</span>
                  </div>
                </div>
                <Desc text={p.caption} />
                {p.hashtags.length > 0 && <p className="tags">{p.hashtags.map((t) => '#' + t).join(' ')}</p>}
                <div className="ytc-actions">
                  <button className="pill-act yes" onClick={() => review.open('approve', p, h(p))}><IconHeart size={20} /> Approve</button>
                  <button className="pill-act" onClick={() => review.open('approve', p, h(p), { when: 'now' })}><IconSend size={20} /> Now</button>
                  <button className="pill-act" onClick={() => review.open('fix', p, h(p))}><IconComment size={20} /> Fix</button>
                  <button className="pill-act" aria-label="Reject" onClick={() => review.open('reject', p, h(p))}><IconX size={20} /></button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}

function Desc({ text }: { text: string | null }) {
  const [open, setOpen] = useState(false);
  if (!text) return null;
  return (
    <p className={`ytc-desc ${open ? 'open' : ''}`} onClick={() => setOpen((o) => !o)}>
      {text}
      {!open && text.length > 140 ? <span className="more"> more</span> : null}
    </p>
  );
}
