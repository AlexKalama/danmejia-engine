import { cachedIntegrations, channelsByBrand, postizConfigured } from '@/lib/postiz';

export const dynamic = 'force-dynamic';

// Which Postiz channel each brand x platform posts to (shown in the approve sheet, grouped by brand).
export async function GET() {
  const tiktok = { locked_privacy: process.env.POSTIZ_TIKTOK_PRIVACY || null, method: process.env.POSTIZ_TIKTOK_METHOD === 'UPLOAD' ? 'UPLOAD' : 'DIRECT_POST' };
  if (!postizConfigured()) return Response.json({ ok: false, error: 'Postiz is not configured', brands: {}, tiktok });
  try {
    const map = channelsByBrand(await cachedIntegrations());
    const brands = Object.fromEntries(
      Object.entries(map).map(([b, m]) => [b, Object.fromEntries(Object.entries(m).map(([p, i]) => [p, { id: i!.id, name: i!.name, picture: i!.picture, identifier: i!.identifier }]))]),
    );
    return Response.json({ ok: true, brands, tiktok });
  } catch (e) {
    return Response.json({ ok: false, error: (e as Error).message, brands: {}, tiktok });
  }
}
