import { createHmac } from 'node:crypto';

// Storyblocks API v2 (https://documentation.storyblocks.com). Auth per request: query params APIKEY,
// EXPIRES (unix s, <= 36 h ahead) and HMAC = hex HMAC-SHA256(key = PRIVATE_KEY + EXPIRES, data = resource path).
// Every search/download also carries user_id + project_id (the real end user / project, for artist revenue).
// Searching is free; a download LICENSES the image and is recorded on the account, so the app downloads
// only when a carousel is rendered for real (approved or planned by the autopilot), never for previews.

const BASE = 'https://api.storyblocks.com';

export interface SbImage {
  id: number;
  title: string;
  thumbnail_url: string;
  preview_url: string;
  aspectRatio?: number;
}

export function storyblocksConfigured(): boolean {
  const e = process.env;
  return !!(e.STORYBLOCKS_PUBLIC_KEY && e.STORYBLOCKS_PRIVATE_KEY && e.STORYBLOCKS_USER_ID && e.STORYBLOCKS_PROJECT_ID);
}

function signed(resource: string, params: Record<string, string | number | boolean | undefined>): string {
  const e = process.env;
  const expires = Math.floor(Date.now() / 1000) + 3600;
  const hmac = createHmac('sha256', `${e.STORYBLOCKS_PRIVATE_KEY}${expires}`).update(resource).digest('hex');
  const q = new URLSearchParams({
    APIKEY: e.STORYBLOCKS_PUBLIC_KEY || '',
    EXPIRES: String(expires),
    HMAC: hmac,
    user_id: e.STORYBLOCKS_USER_ID || '',
    project_id: e.STORYBLOCKS_PROJECT_ID || '',
  });
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== '') q.set(k, String(v));
  return `${BASE}${resource}?${q}`;
}

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url, { signal: AbortSignal.timeout(20_000) });
  if (!res.ok) throw new Error(`Storyblocks ${res.status}: ${(await res.text()).slice(0, 200)}`);
  return res.json() as Promise<T>;
}

/** Search images (free). Portrait first: slides are 4:5. */
export async function searchImages(keywords: string, opts: { page?: number; perPage?: number; orientation?: string } = {}): Promise<SbImage[]> {
  if (!storyblocksConfigured()) throw new Error('Storyblocks keys are not set (STORYBLOCKS_* in deploy/.env)');
  const r = await getJson<{ results: SbImage[] }>(signed('/api/v2/images/search', {
    keywords,
    orientation: opts.orientation ?? 'portrait',
    results_per_page: opts.perPage ?? 24,
    page: opts.page ?? 1,
    safe_search: true,
  }));
  return r.results || [];
}

/** License + download an image (recorded on the account). Returns the JPG bytes. */
export async function downloadImage(id: number | string): Promise<Buffer> {
  if (!storyblocksConfigured()) throw new Error('Storyblocks keys are not set (STORYBLOCKS_* in deploy/.env)');
  const resource = `/api/v2/images/stock-item/download/${encodeURIComponent(String(id))}`;
  const links = await getJson<Record<string, string>>(signed(resource, {}));
  const url = links.JPG || links.jpg || Object.values(links).find((u) => /\.jpe?g/i.test(u)) || Object.values(links)[0];
  if (!url) throw new Error(`Storyblocks: no download link for ${id}`);
  const img = await fetch(url, { signal: AbortSignal.timeout(60_000) });
  if (!img.ok) throw new Error(`Storyblocks image ${id}: HTTP ${img.status}`);
  return Buffer.from(await img.arrayBuffer());
}
