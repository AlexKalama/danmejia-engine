import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { ImageResponse } from 'next/og';
import type { Slide } from './types';

// Renders one 1080x1350 carousel slide (Instagram 4:5, also TikTok photo mode) to PNG with Satori.
// Same renderer for the Studio preview and the final post, so what Dan approves is what goes out.
// Fonts: static instances of Archivo (Expanded Black, Bold) and Inter Tight in assets/fonts (OFL).

export const W = 1080;
export const H = 1350;
const Y = '#FFD400';

type FontDef = { name: string; data: ArrayBuffer; weight: 400 | 600 | 700 | 900; style: 'normal' };
let fontsP: Promise<FontDef[]> | null = null;
function fonts(): Promise<FontDef[]> {
  if (!fontsP) {
    const dir = path.join(process.cwd(), 'assets', 'fonts');
    const load = async (f: string) => {
      const b = await readFile(path.join(dir, f));
      return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer;
    };
    fontsP = Promise.all([
      load('ArchivoExpanded-Black.ttf').then((data) => ({ name: 'ArchivoX', data, weight: 900 as const, style: 'normal' as const })),
      load('Archivo-Bold.ttf').then((data) => ({ name: 'Archivo', data, weight: 700 as const, style: 'normal' as const })),
      load('InterTight-Regular.ttf').then((data) => ({ name: 'Inter', data, weight: 400 as const, style: 'normal' as const })),
      load('InterTight-SemiBold.ttf').then((data) => ({ name: 'Inter', data, weight: 600 as const, style: 'normal' as const })),
    ]);
  }
  return fontsP;
}

export interface RenderOpts {
  total: number;
  series?: string;
  handle?: string;
  /** data: URI or https URL of the background image (licensed JPG, or the watermarked preview in drafts) */
  image?: string | null;
  /** number shown on a point slide (1, 2, 3 ... counting point slides only) */
  pointNo?: number;
  /** QA: hide the main text (chrome stays) so a pixel diff isolates the text exactly */
  hideMain?: boolean;
  /** extra black over the photo (0-0.6), used when QA finds the text area too bright */
  dim?: number;
}
const M = (o: RenderOpts): React.CSSProperties => (o.hideMain ? { opacity: 0 } : {});

/** Text with *key words* in yellow (1-3 per slide, research rule 8). Word spans so Satori wraps it. */
function Rich({ text, size, hl = Y, style }: { text: string; size: number; hl?: string; style?: React.CSSProperties }) {
  // Tokenise by whitespace; '*' toggles yellow and may sit mid-word ("*angry*." keeps the dot attached).
  let on = false;
  const words = text.split(/\s+/).filter(Boolean).map((w) => {
    const segs: { t: string; y: boolean }[] = [];
    for (const piece of w.split(/(\*)/)) {
      if (piece === '*') on = !on;
      else if (piece) segs.push({ t: piece, y: on });
    }
    return segs;
  }).filter((s) => s.length);
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', fontSize: size, ...style }}>
      {words.map((segs, i) => (
        <div key={i} style={{ display: 'flex', marginRight: Math.round(size * 0.27) }}>
          {segs.map((sg, k) => <span key={k} style={{ color: sg.y ? hl : undefined }}>{sg.t}</span>)}
        </div>
      ))}
    </div>
  );
}
const plain = (t: string) => t.replace(/\*/g, '');

const coverSize = (t: string) => (t.length <= 18 ? 118 : t.length <= 34 ? 96 : t.length <= 55 ? 80 : 66);
const headSize = (t: string) => (t.length <= 30 ? 74 : t.length <= 60 ? 62 : 52);

function Frame({ s, o, overlay, children }: { s: Slide; o: RenderOpts; overlay: string; children: React.ReactNode }) {
  return (
    <div style={{ width: W, height: H, display: 'flex', position: 'relative', background: '#0b0b0b', fontFamily: 'Inter', color: '#fff' }}>
      {o.image ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={o.image} width={W} height={H} style={{ position: 'absolute', top: 0, left: 0, width: W, height: H, objectFit: 'cover' }} />
      ) : (
        <div style={{ position: 'absolute', top: 0, left: 0, width: W, height: H, display: 'flex', backgroundImage: 'radial-gradient(circle at 85% 10%, rgba(255,212,0,0.18), rgba(0,0,0,0) 45%)' }} />
      )}
      <div style={{ position: 'absolute', top: 0, left: 0, width: W, height: H, display: 'flex', backgroundImage: overlay }} />
      {o.dim ? <div style={{ position: 'absolute', top: 0, left: 0, width: W, height: H, display: 'flex', background: `rgba(0,0,0,${o.dim})` }} /> : null}
      {/* top bar */}
      <div style={{ position: 'absolute', top: 56, left: 72, right: 72, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 26, letterSpacing: 4, textTransform: 'uppercase', color: Y }}>
          {o.series || ''}
        </div>
        <div style={{ display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 26, color: 'rgba(255,255,255,0.85)', padding: '8px 18px', borderRadius: 999, background: 'rgba(0,0,0,0.45)' }}>
          {`${s.n}/${o.total}`}
        </div>
      </div>
      {children}
      {/* footer */}
      <div style={{ position: 'absolute', bottom: 56, left: 72, right: 72, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', fontSize: 28, fontWeight: 600, color: s.layout === 'cta' ? '#000' : 'rgba(255,255,255,0.9)' }}>{o.handle || '@danmejia3d'}</div>
        {s.n < o.total ? (
          <div style={{ display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 26, letterSpacing: 3, color: '#000', background: Y, padding: '12px 22px', borderRadius: 999 }}>SWIPE →</div>
        ) : (
          <div style={{ display: 'flex' }} />
        )}
      </div>
    </div>
  );
}

function SlideView({ s, o }: { s: Slide; o: RenderOpts }) {
  const sub = (s.sub || '').trim();
  switch (s.layout) {
    case 'cover':
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0.05) 35%, rgba(0,0,0,0.85) 78%, rgba(0,0,0,0.95) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, bottom: 170, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <div style={{ display: 'flex', width: 120, height: 12, background: Y, marginBottom: 34 }} />
            <Rich text={s.text} size={coverSize(plain(s.text))} style={{ fontFamily: 'ArchivoX', fontWeight: 900, lineHeight: 0.98, textTransform: 'uppercase', color: '#fff' }} />
            {sub ? <Rich text={sub} size={38} style={{ marginTop: 30, lineHeight: 1.3, color: 'rgba(255,255,255,0.88)' }} /> : null}
          </div>
        </Frame>
      );
    case 'point':
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.72) 50%, rgba(0,0,0,0.9) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, top: 230, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <div style={{ display: 'flex', fontFamily: 'ArchivoX', fontWeight: 900, fontSize: 150, color: Y, lineHeight: 1 }}>{String(o.pointNo ?? Math.max(1, s.n - 1)).padStart(2, '0')}</div>
            <Rich text={s.text} size={headSize(plain(s.text))} style={{ marginTop: 34, fontFamily: 'Archivo', fontWeight: 700, lineHeight: 1.08 }} />
            {sub ? <Rich text={sub} size={40} style={{ marginTop: 34, lineHeight: 1.38, color: 'rgba(255,255,255,0.9)' }} /> : null}
          </div>
        </Frame>
      );
    case 'quote':
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.8) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, top: 220, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <div style={{ display: 'flex', fontFamily: 'ArchivoX', fontWeight: 900, fontSize: 220, color: Y, lineHeight: 0.8, height: 150 }}>“</div>
            <Rich text={s.text} size={plain(s.text).length > 90 ? 52 : 62} style={{ fontWeight: 600, lineHeight: 1.22 }} />
            {sub ? <div style={{ display: 'flex', marginTop: 40, fontFamily: 'Archivo', fontWeight: 700, fontSize: 32, letterSpacing: 2, color: Y, textTransform: 'uppercase' }}>{`— ${plain(sub)}`}</div> : null}
          </div>
        </Frame>
      );
    case 'list': {
      const items = sub.split(/\n+/).map((x) => x.replace(/^[-•*\d.)\s]+/, '').trim()).filter(Boolean).slice(0, 7);
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.88) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, top: 200, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <div style={{ display: 'flex', fontFamily: 'ArchivoX', fontWeight: 900, fontSize: 64, lineHeight: 1.02, textTransform: 'uppercase', color: Y, marginBottom: 40 }}>{plain(s.text)}</div>
            {items.map((it, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'flex-start', marginBottom: 26 }}>
                <div style={{ display: 'flex', width: 46, height: 46, borderRadius: 10, background: Y, color: '#000', fontFamily: 'Archivo', fontWeight: 700, fontSize: 30, alignItems: 'center', justifyContent: 'center', marginRight: 26, marginTop: 4 }}>✓</div>
                <Rich text={it} size={40} style={{ flex: 1, lineHeight: 1.3 }} />
              </div>
            ))}
          </div>
        </Frame>
      );
    }
    case 'cta':
      return (
        <div style={{ width: W, height: H, display: 'flex', position: 'relative', background: Y, color: '#000', fontFamily: 'Inter' }}>
          <div style={{ position: 'absolute', top: 56, right: 72, display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 26, padding: '8px 18px', borderRadius: 999, background: 'rgba(0,0,0,0.12)' }}>{`${s.n}/${o.total}`}</div>
          <div style={{ position: 'absolute', left: 72, right: 72, top: 300, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <div style={{ display: 'flex', fontFamily: 'ArchivoX', fontWeight: 900, fontSize: coverSize(plain(s.text)), lineHeight: 0.98, textTransform: 'uppercase' }}>{plain(s.text)}</div>
            {sub ? <div style={{ display: 'flex', marginTop: 40, fontSize: 42, lineHeight: 1.35, fontWeight: 600 }}>{plain(sub)}</div> : null}
          </div>
          <div style={{ position: 'absolute', left: 72, bottom: 120, display: 'flex', alignItems: 'center' }}>
            <div style={{ display: 'flex', background: '#000', color: Y, fontFamily: 'Archivo', fontWeight: 700, fontSize: 34, padding: '20px 34px', borderRadius: 999 }}>{`Follow ${o.handle || '@danmejia3d'}`}</div>
          </div>
        </div>
      );
    case 'split':
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.9) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, top: 150, bottom: 150, display: 'flex', flexDirection: 'column', justifyContent: 'center', ...M(o) }}>
            <div style={{ display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 28, letterSpacing: 5, color: 'rgba(255,255,255,0.6)' }}>INSTEAD OF</div>
            <div style={{ display: 'flex', marginTop: 18, fontWeight: 600, fontSize: 54, lineHeight: 1.2, color: 'rgba(255,255,255,0.75)', textDecoration: 'line-through' }}>{plain(s.text)}</div>
            <div style={{ display: 'flex', width: 120, height: 8, background: Y, marginTop: 56, marginBottom: 40 }} />
            <div style={{ display: 'flex', fontFamily: 'Archivo', fontWeight: 700, fontSize: 28, letterSpacing: 5, color: Y }}>TRY</div>
            <div style={{ display: 'flex', marginTop: 18, fontFamily: 'Archivo', fontWeight: 700, fontSize: 62, lineHeight: 1.12, color: Y }}>{plain(sub || '')}</div>
          </div>
        </Frame>
      );
    case 'story':
    default:
      return (
        <Frame s={s} o={o} overlay="linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0.6) 45%, rgba(0,0,0,0.92) 100%)">
          <div style={{ position: 'absolute', left: 72, right: 72, bottom: 190, display: 'flex', flexDirection: 'column', ...M(o) }}>
            <Rich text={s.text} size={plain(s.text).length > 120 ? 46 : 56} style={{ fontWeight: 600, lineHeight: 1.25 }} />
            {sub ? <div style={{ display: 'flex', marginTop: 28, fontSize: 38, lineHeight: 1.35, color: Y, fontWeight: 600 }}>{plain(sub)}</div> : null}
          </div>
        </Frame>
      );
  }
}

export async function renderSlidePng(s: Slide, o: RenderOpts): Promise<Buffer> {
  const res = new ImageResponse(<SlideView s={s} o={o} />, { width: W, height: H, fonts: await fonts() });
  return Buffer.from(await res.arrayBuffer());
}

export function slideResponse(s: Slide, o: RenderOpts, fontsReady: FontDef[]): ImageResponse {
  return new ImageResponse(<SlideView s={s} o={o} />, { width: W, height: H, fonts: fontsReady, headers: { 'Cache-Control': 'private, max-age=60' } });
}

export { fonts as loadSlideFonts };
