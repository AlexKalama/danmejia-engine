'use client';
import { useEffect, useState } from 'react';
import type { Insights as Data } from '@/lib/analytics';
import { api, compact, withBrand } from './api';
import { useReview } from './review';

// Insights: growth (followers, views), engagement (saves, shares), conversion funnel
// (views -> profile visits -> link clicks -> installs -> trials -> paid), output and review health.
// Charts are single-series, brand yellow on black, tap a bar/point to read its value.

type D = Omit<Data, 'top'> & { top: (Data['top'][number] & { thumb_url: string | null })[] };
const PL: Record<string, string> = { youtube: 'YouTube', instagram: 'Instagram', tiktok: 'TikTok' };
const FMT: Record<string, string> = { '9x16': 'Shorts', '16x9': 'Long-form', '4x5': 'Carousels' };

function delta(cur: number, prev: number | null | undefined): { txt: string; dir: 'up' | 'down' | 'flat' } | null {
  if (prev === null || prev === undefined || prev === 0) return null;
  const p = ((cur - prev) / prev) * 100;
  return { txt: `${p >= 0 ? '▲' : '▼'} ${Math.abs(p).toFixed(Math.abs(p) < 10 ? 1 : 0)}%`, dir: p > 0.5 ? 'up' : p < -0.5 ? 'down' : 'flat' };
}

export function Insights() {
  const { brand } = useReview();
  const [days, setDays] = useState(30);
  const [d, setD] = useState<D | null>(null);
  const [err, setErr] = useState<string | null>(null);
  useEffect(() => {
    setD(null);
    api.get<D>(withBrand(`/api/insights?days=${days}`, brand)).then(setD).catch((e) => setErr(e.message));
  }, [days, brand]);

  if (err) return <p className="muted pad">Could not load insights: {err}</p>;
  if (!d) return <p className="muted pad">Loading insights…</p>;

  const followersNow = d.followers.reduce((a, f) => a + (f.now || 0), 0);
  const followersBefore = d.followers.every((f) => f.before !== null) ? d.followers.reduce((a, f) => a + (f.before || 0), 0) : null;
  const acc = (m: string) => d.account.find((a) => a.metric === m);
  const conv = (e: string) => d.conversions.find((c) => c.event === e);
  const views = d.posts.totals.views || acc('views')?.total || 0;
  const tiles = [
    { k: 'New followers', v: followersBefore !== null ? followersNow - followersBefore : followersNow, sub: `${compact(followersNow)} total`, series: undefined as number[] | undefined, prev: null as number | null },
    { k: 'Views', v: views, prev: d.posts.prev.views ?? acc('views')?.prev ?? null, series: acc('views')?.series.map((s) => s.value) || acc('impressions')?.series.map((s) => s.value) },
    { k: 'Saves', v: d.posts.totals.saves || 0, prev: d.posts.prev.saves ?? null },
    { k: 'Shares', v: d.posts.totals.shares || 0, prev: d.posts.prev.shares ?? null },
    { k: 'Profile visits', v: acc('profile_views')?.total || 0, prev: acc('profile_views')?.prev ?? null, series: acc('profile_views')?.series.map((s) => s.value) },
    { k: 'Link clicks', v: conv('click')?.n || acc('link_clicks')?.total || 0, prev: conv('click')?.prev ?? null },
    { k: 'App installs', v: conv('install')?.n || 0, prev: conv('install')?.prev ?? null },
    { k: 'Paid', v: conv('paid')?.n || 0, prev: conv('paid')?.prev ?? null, sub: conv('paid')?.value ? `$${compact(conv('paid')!.value)} revenue` : undefined },
  ];
  const noData = !d.followers.length && !d.account.length && !Object.keys(d.posts.totals).length && !d.conversions.some((c) => c.n);
  const approvalRate = d.review.approve + d.review.reject + d.review.fix > 0 ? Math.round((d.review.approve / (d.review.approve + d.review.reject + d.review.fix)) * 100) : null;
  const weeks = [...new Set(d.output.map((o) => o.week))].slice(-8);
  const perWeek = weeks.map((w) => d.output.filter((o) => o.week === w).reduce((a, o) => a + o.n, 0));

  return (
    <div className="insights">
      <div className="seg">
        {[7, 30, 90].map((n) => <button key={n} className={days === n ? 'on' : ''} onClick={() => setDays(n)}>{n} days</button>)}
      </div>
      {noData && <p className="note">Numbers fill in once posts are live: the app pulls Postiz analytics every 6 h, and installs / trials / paid arrive through the conversions webhook.</p>}

      <div className="tiles">
        {tiles.map((t) => {
          const dl = delta(t.v, t.prev);
          return (
            <div key={t.k} className="tile">
              <span className="tile-k">{t.k}</span>
              <b className="tile-v">{compact(t.v)}</b>
              <span className={`tile-d ${dl?.dir || ''}`}>{dl ? `${dl.txt} vs prev ${days}d` : t.sub || ' '}</span>
              {t.series && t.series.length > 1 ? <Spark values={t.series} label={t.k} /> : null}
            </div>
          );
        })}
      </div>

      <h4 className="ins-h">Followers by platform</h4>
      {d.followers.length ? (
        <div className="rows">
          {d.followers.map((f) => {
            const dl = delta(f.now, f.before);
            return (
              <div key={f.platform} className="row">
                <span>{PL[f.platform] || f.platform}</span>
                <b>{compact(f.now)}</b>
                <span className={`tile-d ${dl?.dir || ''}`}>{f.before !== null ? `${f.now - f.before >= 0 ? '+' : ''}${compact(f.now - f.before)}` : ''}</span>
              </div>
            );
          })}
        </div>
      ) : <p className="muted">No follower data yet.</p>}

      <h4 className="ins-h">Conversion funnel</h4>
      <Funnel steps={d.funnel} />

      <h4 className="ins-h">Output per week</h4>
      {weeks.length ? (
        <>
          <Bars values={perWeek} labels={weeks.map((w) => new Date(w + 'T12:00:00').toLocaleDateString([], { day: 'numeric', month: 'short' }))} unit="posts" />
          <p className="muted tiny">
            Last {days} days: {d.posts.byFormat.map((b) => `${b.posted} ${FMT[b.format] || b.format}`).join(' · ') || 'nothing posted'}
          </p>
        </>
      ) : <p className="muted">Nothing posted yet.</p>}

      {d.posts.byFormat.length > 0 && (
        <table className="tbl">
          <thead><tr><th>Format</th><th>Posted</th><th>Views</th><th>Saves</th><th>Shares</th></tr></thead>
          <tbody>
            {d.posts.byFormat.map((b) => (
              <tr key={b.format}><td>{FMT[b.format] || b.format}</td><td>{b.posted}</td><td>{compact(b.views)}</td><td>{compact(b.saves)}</td><td>{compact(b.shares)}</td></tr>
            ))}
          </tbody>
        </table>
      )}

      <h4 className="ins-h">Top posts</h4>
      {d.top.length ? (
        <div className="top-grid">
          {d.top.map((t) => (
            <div key={t.id} className={`top-cell ${t.format === '16x9' ? 'h' : ''}`}>
              {t.thumb_url ? <img src={t.thumb_url} alt="" /> : null}
              <span className="top-v">▶ {compact(t.views)}</span>
              <span className="top-s">{compact(t.saves)} saves</span>
            </div>
          ))}
        </div>
      ) : <p className="muted">No post metrics yet.</p>}

      <h4 className="ins-h">Your review</h4>
      <div className="rows">
        <div className="row"><span>Approval rate</span><b>{approvalRate === null ? '–' : `${approvalRate}%`}</b><span className="muted">{d.review.approve} ♥ · {d.review.reject} ✕ · {d.review.fix} fixes</span></div>
        {d.review.topReasons.map((r) => (
          <div className="row" key={r.reason}><span>{r.reason}</span><b>{r.n}</b><span className="muted">rejects</span></div>
        ))}
      </div>

      <h4 className="ins-h">Pipeline now</h4>
      <div className="pipe">
        {['planned', 'rendering', 'ready', 'approved', 'scheduled', 'posted', 'fix_requested', 'rejected'].map((s) => (
          <span key={s} className="pipe-c"><b>{d.pipeline[s] || 0}</b>{s.replace('_', ' ')}</span>
        ))}
      </div>
    </div>
  );
}

function Spark({ values, label }: { values: number[]; label: string }) {
  const [hi, setHi] = useState<number | null>(null);
  const w = 140, h = 34, max = Math.max(...values, 1), min = Math.min(...values, 0);
  const x = (i: number) => (i / (values.length - 1)) * w;
  const y = (v: number) => h - 2 - ((v - min) / (max - min || 1)) * (h - 6);
  const pts = values.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  return (
    <svg className="spark" viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`${label} trend`}
      onPointerMove={(e) => { const r = (e.currentTarget as SVGElement).getBoundingClientRect(); setHi(Math.round(((e.clientX - r.left) / r.width) * (values.length - 1))); }}
      onPointerLeave={() => setHi(null)}>
      <polygon points={`0,${h} ${pts} ${w},${h}`} fill="rgba(255,212,0,0.12)" />
      <polyline points={pts} fill="none" stroke="#FFD400" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
      {hi !== null && values[hi] !== undefined ? (
        <>
          <circle cx={x(hi)} cy={y(values[hi])} r="4" fill="#FFD400" stroke="#0e0e0e" strokeWidth="2" />
          <text x={Math.min(w - 2, Math.max(2, x(hi)))} y="10" textAnchor={x(hi) > w / 2 ? 'end' : 'start'} className="spark-t">{compact(values[hi])}</text>
        </>
      ) : null}
    </svg>
  );
}

function Bars({ values, labels, unit }: { values: number[]; labels: string[]; unit: string }) {
  const [hi, setHi] = useState<number | null>(values.length - 1);
  const max = Math.max(...values, 1);
  return (
    <div className="bars" role="img" aria-label={`${unit} per week`}>
      <div className="bars-read">{hi !== null ? `${labels[hi]}: ${values[hi]} ${unit}` : ' '}</div>
      <div className="bars-plot">
        {values.map((v, i) => (
          <button key={i} className={`bar ${hi === i ? 'on' : ''}`} style={{ height: `${Math.max(3, (v / max) * 100)}%` }} onClick={() => setHi(i)} onMouseEnter={() => setHi(i)} aria-label={`${labels[i]}: ${v}`} />
        ))}
      </div>
      <div className="bars-x">{labels.map((l, i) => <span key={i}>{i === 0 || i === labels.length - 1 ? l : ''}</span>)}</div>
    </div>
  );
}

function Funnel({ steps }: { steps: { step: string; value: number }[] }) {
  const max = Math.max(...steps.map((s) => s.value), 1);
  return (
    <div className="funnel">
      {steps.map((s, i) => {
        const prev = i > 0 ? steps[i - 1].value : null;
        const rate = prev ? (s.value / prev) * 100 : null;
        return (
          <div key={s.step} className="fn-row">
            <span className="fn-k">{s.step}</span>
            <div className="fn-bar"><i style={{ width: `${Math.max(s.value ? 2 : 0, (s.value / max) * 100)}%` }} /></div>
            <b className="fn-v">{compact(s.value)}</b>
            <span className="fn-r">{rate !== null && prev ? `${rate < 1 ? rate.toFixed(2) : rate.toFixed(1)}%` : ''}</span>
          </div>
        );
      })}
    </div>
  );
}
