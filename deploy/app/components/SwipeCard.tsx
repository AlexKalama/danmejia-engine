'use client';
import { useRef, useState, type CSSProperties, type ReactNode } from 'react';

const THRESHOLD = 90;

/**
 * Horizontal swipe on a card: right = approve, left = reject. Vertical movement stays native
 * scrolling (touch-action: pan-y), so the feed still scrolls like TikTok.
 */
export function SwipeCard({
  onRight, onLeft, children, className, style,
}: { onRight: () => void; onLeft: () => void; children: ReactNode; className?: string; style?: CSSProperties }) {
  const start = useRef<{ x: number; y: number; id: number } | null>(null);
  const [dx, setDx] = useState(0);
  const horizontal = useRef(false);
  const moved = useRef(false);

  const reset = () => {
    start.current = null;
    horizontal.current = false;
    setDx(0);
  };

  return (
    <div
      className={className}
      style={{ ...style, touchAction: 'pan-y', position: 'relative' }}
      onPointerDown={(e) => {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        if ((e.target as HTMLElement).closest('[data-noswipe]')) return;
        start.current = { x: e.clientX, y: e.clientY, id: e.pointerId };
        moved.current = false;
      }}
      onPointerMove={(e) => {
        const s = start.current;
        if (!s || s.id !== e.pointerId) return;
        const mx = e.clientX - s.x;
        const my = e.clientY - s.y;
        if (!horizontal.current) {
          if (Math.abs(mx) > 12 && Math.abs(mx) > Math.abs(my) * 1.3) {
            horizontal.current = true;
            (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
          } else if (Math.abs(my) > 12) {
            start.current = null;
            return;
          } else return;
        }
        moved.current = true;
        setDx(mx);
      }}
      onPointerUp={() => {
        if (horizontal.current) {
          if (dx > THRESHOLD) onRight();
          else if (dx < -THRESHOLD) onLeft();
        }
        reset();
      }}
      onPointerCancel={reset}
      onClickCapture={(e) => {
        if (moved.current) {
          e.stopPropagation();
          e.preventDefault();
          moved.current = false;
        }
      }}
    >
      <div className="swipe-inner" style={{ transform: dx ? `translateX(${dx}px) rotate(${dx / 40}deg)` : undefined, transition: dx ? 'none' : 'transform .25s ease' }}>
        {children}
      </div>
      {dx !== 0 && (
        <div className={`stamp ${dx > 0 ? 'stamp-yes' : 'stamp-no'}`} style={{ opacity: Math.min(1, Math.abs(dx) / THRESHOLD) }}>
          {dx > 0 ? 'APPROVE' : 'REJECT'}
        </div>
      )}
    </div>
  );
}

/** Drag up on this strip (or tap it) to open the fix note. touch-action:none so the drag is ours. */
export function PullUp({ onUp, children, className }: { onUp: () => void; children: ReactNode; className?: string }) {
  const y0 = useRef<number | null>(null);
  const [dy, setDy] = useState(0);
  return (
    <div
      data-noswipe
      className={className}
      style={{ touchAction: 'none', transform: dy < 0 ? `translateY(${Math.max(dy, -80) / 2}px)` : undefined }}
      onPointerDown={(e) => {
        y0.current = e.clientY;
        (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
      }}
      onPointerMove={(e) => y0.current !== null && setDy(e.clientY - y0.current)}
      onPointerUp={() => {
        if (dy < -50) onUp();
        y0.current = null;
        setDy(0);
      }}
      onPointerCancel={() => {
        y0.current = null;
        setDy(0);
      }}
    >
      {children}
    </div>
  );
}
