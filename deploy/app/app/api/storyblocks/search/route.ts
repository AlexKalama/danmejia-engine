import { searchImages, storyblocksConfigured } from '@/lib/storyblocks';

// GET /api/storyblocks/search?q=monk+temple&page=1 -> watermarked previews (free). Licensing happens at render time.
export const dynamic = 'force-dynamic';

export async function GET(req: Request) {
  const u = new URL(req.url);
  const kw = (u.searchParams.get('q') || '').trim().slice(0, 120);
  if (!kw) return Response.json({ results: [] });
  if (!storyblocksConfigured()) return Response.json({ results: [], error: 'Storyblocks keys are not set on the server (STORYBLOCKS_* in deploy/.env)' });
  try {
    const results = await searchImages(kw, { page: Number(u.searchParams.get('page') || 1), orientation: u.searchParams.get('o') || 'portrait' });
    return Response.json({ results: results.map((r) => ({ id: r.id, title: r.title, thumb: r.thumbnail_url, preview: r.preview_url })) });
  } catch (e) {
    return Response.json({ results: [], error: (e as Error).message });
  }
}
