'use client';
import { useCallback, useEffect, useMemo, useState } from 'react';
import type { Piece } from '@/lib/types';
import { api } from './api';
import { useNav } from './nav';
import { useReview, type Hooks } from './review';
import { ShortsFeed } from './ShortsFeed';

/** Reels: every ready 9:16 piece, full-screen vertical snap feed. ?start=<id> opens at that piece. */
export function ReelsPage() {
  const review = useReview();
  const nav = useNav();
  const start = nav.reelStart;
  const [pieces, setPieces] = useState<Piece[] | null>(null);
  const [focus, setFocus] = useState<string | null>(start);
  useEffect(() => { if (start) setFocus(start); }, [start]);
  const [err, setErr] = useState<string | null>(null);

  const { brand } = review;
  useEffect(() => {
    setPieces(null);
    api.feed('9x16', null, brand).then((r) => setPieces(r.pieces)).catch((e) => setErr(e.message));
  }, [brand]);

  const hooksFor = useCallback((p: Piece): Hooks => {
    let index = -1;
    return {
      removed: () => setPieces((cur) => {
        if (!cur) return cur;
        index = cur.findIndex((x) => x.id === p.id);
        setFocus(null);
        return cur.filter((x) => x.id !== p.id);
      }),
      restored: (back) => {
        setPieces((cur) => {
          if (!cur) return cur;
          const out = cur.filter((x) => x.id !== back.id);
          out.splice(Math.max(0, Math.min(index < 0 ? 0 : index, out.length)), 0, back);
          return out;
        });
        setFocus(back.id);
      },
    };
  }, []);
  const cache = useMemo(() => new Map<string, Hooks>(), []);
  const h = (p: Piece) => {
    if (!cache.has(p.id)) cache.set(p.id, hooksFor(p));
    return cache.get(p.id)!;
  };

  if (err) return <div className="empty">Could not load: {err}</div>;
  if (!pieces) return <div className="empty">Loading…</div>;
  if (!pieces.length) return <div className="empty"><p className="big-empty">No Shorts waiting.</p><p>Everything vertical has been reviewed.</p></div>;
  return (
    <ShortsFeed
      pieces={pieces}
      focusId={focus}
      onAct={(kind, p) => review.open(kind, p, h(p))}
      onLike={(p) => void review.quickApprove(p, h(p))}
      onNow={(p) => review.open('approve', p, h(p), { when: 'now' })}
    />
  );
}
