// Local test data: applies deploy/schema.sql, wipes the tables, and seeds 8 ready pieces that point at
// real finished files in out/ (symlinked into LOCAL_STORAGE_DIR under the R2 key layout). Thumbs via ffmpeg.
// Usage: DATABASE_URL=... LOCAL_STORAGE_DIR=.local/storage node scripts/seed-local.mjs
import pg from 'pg';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, symlinkSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, '../../..');
const store = path.resolve(process.env.LOCAL_STORAGE_DIR || '.local/storage');
const out = (p) => path.join(repo, 'out', p);

const SOURCES = [
  { key: 'sh', title: 'Shanghai - Everything Has a Checkout Date', kind: 'vlog360', drive: 'local-shanghai' },
  { key: 'book', title: 'Book doc ep 1 - Why Your Mind Always Wants More', kind: 'book_doc', drive: 'local-bookdoc' },
  { key: 'lpr', title: 'Luang Pi River - The 3 Levels of Samadhi', kind: 'interview', drive: 'local-lpr' },
];

const SH = '2026-11-19/pending/SHANGHAI-SHORTS/';
const PIECES = [
  { src: 'sh', format: '9x16', recipe: 'dan-shorts-chop', file: SH + 'S1 - Everything Has a Checkout Date.mp4',
    title: 'Everything Has a Checkout Date', hook: 'Everything has a checkout date',
    caption: 'The hotel, the trip, this body. Nothing here is yours to keep, and that is exactly why it is precious.',
    hashtags: ['shanghai', 'impermanence', 'monklife', 'travel'] },
  { src: 'sh', format: '9x16', recipe: 'dan-shorts-chop', file: SH + "S2 - You Don't Have To. You Get To..mp4",
    title: "You Don't Have To. You Get To.", hook: "You don't have to. You get to.",
    caption: 'One word changes the whole day. Try it on the next thing you are dreading.',
    hashtags: ['mindset', 'gratitude', 'shanghai'] },
  { src: 'sh', format: '9x16', recipe: 'dan-shorts-chop', file: SH + 'S3 - Be Your Own Best Friend.mp4',
    title: 'Be Your Own Best Friend', hook: 'Would you talk to a friend like that?',
    caption: 'The voice in your head is with you 24/7. Make it a kind one.',
    hashtags: ['selflove', 'meditation', 'innercritic'] },
  { src: 'sh', format: '9x16', recipe: 'dan-shorts-chop', file: SH + 'S4 - How to Pay in China.mp4',
    title: 'How to Pay in China', hook: 'Your card is useless in China',
    caption: 'Alipay + WeChat Pay, set up before you land. Here is exactly how.',
    hashtags: ['china', 'travelchina', 'alipay', 'traveltips'] },
  { src: 'sh', format: '9x16', recipe: 'dan-shorts-chop', file: SH + 'S5 - The Apps You Need in China.mp4',
    title: 'The Apps You Need in China', hook: 'Download these before you fly',
    caption: 'Maps, translation, payments, a VPN. The 5 apps that saved me in Shanghai.',
    hashtags: ['china', 'shanghai', 'travelhacks'] },
  { src: 'sh', format: '16x9', recipe: 'dan-masterpiece-edit', file: '2026-11-16/pending/SHANGHAI-WISDOM-V2/Everything Has a Checkout Date - Shanghai v2 (1080p preview).mp4',
    title: 'Everything Has a Checkout Date | A Monk in Shanghai', hook: 'Everything has a checkout date',
    caption: '24 hours in Shanghai as a former monk: payments, apps, the city at night, and the one lesson that kept showing up.\n\n0:00 Checkout\n2:10 Getting around\n6:30 The lesson',
    hashtags: ['shanghai', 'china', 'travelvlog', 'buddhism'] },
  { src: 'book', format: '16x9', recipe: 'dan-book-doc', file: '2026-11-20/pending/BOOK-DOC-EP1/WHY YOUR MIND ALWAYS WANTS MORE (1080p).mp4',
    title: 'WHY Your Mind ALWAYS Wants MORE | The Trap Nobody Warns You About', hook: 'You got everything you wanted. Why isn\'t it enough?',
    caption: "You can spend months wanting something... and once you finally get it, your mind quietly moves the finish line. This is hedonic adaptation.\n\n0:00 The thing nobody warns you about\n2:28 Hedonic adaptation\n3:34 The number that never feels like enough",
    hashtags: ['hedonicadaptation', 'buddhism', 'mindfulness', 'psychology'] },
  { src: 'lpr', format: '16x9', recipe: 'dan-cinematic-edit', file: '2026-11-08/pending/LUANG-PI-RIVER-LEVELS-OF-SAMADHI/LUANG PI RIVER THE 3 LEVELS OF SAMADHI.mp4',
    title: 'A Thai Monk Explains the 3 Levels of Samadhi', hook: 'Why you only see chaos',
    caption: 'Luang Pi River on the three levels of concentration, and what a taste of real stillness feels like.',
    hashtags: ['samadhi', 'meditation', 'thaimonk', 'buddhism'] },
];

const probe = (f) => Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim());

const client = new pg.Client({ connectionString: process.env.DATABASE_URL });
await client.connect();
await client.query(readFileSync(path.join(repo, 'deploy/schema.sql'), 'utf8'));
await client.query('TRUNCATE feedback, jobs, pieces, sources RESTART IDENTITY CASCADE');
rmSync(path.join(store, 'pieces'), { recursive: true, force: true });

const srcIds = {};
for (const s of SOURCES) {
  const { rows } = await client.query(
    `INSERT INTO sources (drive_file_id, title, kind, status) VALUES ($1,$2,$3,'done') RETURNING id`,
    [s.drive, s.title, s.kind],
  );
  srcIds[s.key] = rows[0].id;
}

let n = 0;
for (const [i, p] of PIECES.entries()) {
  const file = out(p.file);
  if (!existsSync(file)) {
    console.warn('missing, skipped:', file);
    continue;
  }
  const { rows } = await client.query(
    `INSERT INTO pieces (source_id, format, recipe, title, hook, caption, hashtags, duration_s, status, created_at)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,'ready', now() - make_interval(mins => $9)) RETURNING id`,
    [srcIds[p.src], p.format, p.recipe, p.title, p.hook, p.caption, p.hashtags, probe(file), i],
  );
  const id = rows[0].id;
  const dir = path.join(store, 'pieces', id);
  mkdirSync(dir, { recursive: true });
  symlinkSync(file, path.join(dir, 'video.mp4'));
  const scale = p.format === '9x16' ? 'scale=1080:1920' : 'scale=1280:720';
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', '4', '-i', file, '-frames:v', '1', '-vf', scale, '-q:v', '3', path.join(dir, 'thumb.jpg')]);
  await client.query(`UPDATE pieces SET video_key=$2, thumb_key=$3 WHERE id=$1`, [id, `pieces/${id}/video.mp4`, `pieces/${id}/thumb.jpg`]);
  n++;
  console.log(`seeded ${p.format} ${p.title}`);
}
console.log(`${n} ready pieces, storage ${store}`);

// ---- carousels (format 4x5): two planned by "the autopilot" (the app renders them -> ready), one Studio draft
const carousels = JSON.parse(readFileSync(path.join(here, 'fixtures', 'carousel-seed.json'), 'utf8'));
const { rows: studioRows } = await client.query(
  `INSERT INTO sources (drive_file_id, title, kind, status) VALUES ('app-carousel-studio','Carousel Studio','studio','done') RETURNING id`);
for (const c of carousels) {
  const slides = { storyline: c.storyline, series: c.series, slides: c.slides.map((s, i) => ({ n: i + 1, ...s })) };
  await client.query(
    `INSERT INTO pieces (source_id, format, recipe, title, hook, caption, hashtags, status, platforms, slides, qa, updated_at, brand)
     VALUES ($1,'4x5','dan-carousel',$2,$3,$4,$5,'planned','{instagram,tiktok}',$6,$7, now() - interval '1 minute', $8)`,
    [c.studio ? studioRows[0].id : srcIds.sh, c.title, c.hook, c.caption, c.hashtags, JSON.stringify(slides), JSON.stringify(c.studio ? { studio_draft: true } : {}), c.brand || 'dan'],
  );
  console.log(`seeded carousel ${c.title}${c.studio ? ' (studio draft)' : ''}`);
}

// ---- history for Insights: posted pieces over the last 8 weeks + conversions
const s6 = out('2026-11-19/pending/SHANGHAI-SHORTS/S6 - 24 Hours in Shanghai.mp4');
const posted = [];
for (let w = 1; w <= 8; w++) {
  for (let k = 0; k < (w % 3) + 2; k++) {
    const when = new Date(Date.now() - (w * 7 - k * 2) * 86400000).toISOString();
    const fmt = k % 3 === 2 ? '16x9' : '9x16';
    const { rows } = await client.query(
      `INSERT INTO pieces (source_id, format, recipe, title, hook, status, platforms, scheduled_at, postiz_post_ids, duration_s, updated_at)
       VALUES ($1,$2,'dan-shorts-chop',$3,$3,'posted',$4,$5,$6,80,$5) RETURNING id`,
      [srcIds.sh, fmt, `Past post W${w}.${k}`, fmt === '9x16' ? ['youtube', 'instagram', 'tiktok'] : ['youtube'], when,
       JSON.stringify(Object.fromEntries((fmt === '9x16' ? ['youtube', 'instagram', 'tiktok'] : ['youtube']).map((p) => [p, { postId: `hist-${w}-${k}-${p}`, integration: `int-${p.slice(0, 2)}-1`, state: 'PUBLISHED', releaseURL: `https://example.com/${p}/hist-${w}-${k}` }])))],
    );
    posted.push(rows[0].id);
  }
}
if (existsSync(s6)) for (const id of posted) {
  const dir = path.join(store, 'pieces', id); mkdirSync(dir, { recursive: true });
  symlinkSync(path.join(store, 'pieces', (await client.query(`SELECT id FROM pieces WHERE format='9x16' AND status='ready' LIMIT 1`)).rows[0].id, 'thumb.jpg'), path.join(dir, 'thumb.jpg'));
  await client.query(`UPDATE pieces SET thumb_key=$2 WHERE id=$1`, [id, `pieces/${id}/thumb.jpg`]);
}
for (let i = 0; i < 160; i++) {
  const ev = i % 16 === 0 ? 'paid' : i % 7 === 0 ? 'trial' : i % 3 === 0 ? 'install' : 'click';
  const plat = ['youtube', 'instagram', 'tiktok'][i % 3];
  await client.query(`INSERT INTO conversions (piece_id, platform, event, value, utm, created_at) VALUES ($1,$2,$3,$4,$5, now() - make_interval(hours => $6))`,
    [posted[i % posted.length], plat, ev, ev === 'paid' ? 59.99 : null, JSON.stringify({ source: plat, medium: 'social', campaign: 'autopilot' }), (i * 9) % (55 * 24)]);
}
await client.query(`INSERT INTO feedback (piece_id, kind, note, created_at) SELECT id, 'approve', 'platforms=youtube; when=slot', scheduled_at - interval '1 day' FROM pieces WHERE status='posted'`);
for (const [r, k] of [['Weak hook', 4], ['Boring middle', 2], ['Captions wrong', 1]]) for (let i = 0; i < k; i++)
  await client.query(`INSERT INTO feedback (kind, note, created_at) VALUES ('reject', $1, now() - make_interval(days => $2))`, [r, i * 3 + 1]);
console.log(`seeded ${posted.length} past posts, 160 conversions, review history`);
await client.query(`INSERT INTO sources (drive_file_id, title, status, brand, r2_key) VALUES ('app-upload-seed-1','Morning talk on attention (recorded in app)','planning','dan','sources/x/original.mp4'),
  ('app-upload-seed-2','DepthMe: how the evening wind-down works','uploaded','depthme','sources/y/original.mp4')`);
await client.end();
