// Two brands in one app: Dan's personal channels and DepthMe (the app). Every source and piece has a
// brand (schema.sql pieces.brand / sources.brand). Handles are display-only; posting goes to the
// Postiz channels mapped to the brand (lib/postiz.ts channelsByBrand).

export type Brand = 'dan' | 'depthme' | 'james';
export type BrandFilter = Brand | 'all';
export const BRAND_IDS: Brand[] = ['dan', 'depthme', 'james'];

export interface BrandInfo {
  id: Brand;
  name: string;
  handle: string;
  initial: string;
  tagline: string;
  platforms: ('youtube' | 'instagram' | 'tiktok')[]; // channels this brand normally posts to
}

export const BRANDS: Record<Brand, BrandInfo> = {
  dan: {
    id: 'dan', name: 'Dan Mejia', handle: process.env.NEXT_PUBLIC_BRAND_DAN_HANDLE || '@danmejia3d', initial: 'D',
    tagline: 'Monk wisdom, meditation, travel lessons', platforms: ['youtube', 'instagram', 'tiktok'],
  },
  depthme: {
    id: 'depthme', name: 'DepthMe', handle: process.env.NEXT_PUBLIC_BRAND_DEPTHME_HANDLE || '@depthme.app', initial: 'Dm',
    tagline: 'The app and the book: train your perception', platforms: ['instagram', 'tiktok'],
  },
  james: {
    id: 'james', name: 'James Epale', handle: process.env.NEXT_PUBLIC_BRAND_JAMES_HANDLE || '@jamesepale', initial: 'J',
    tagline: 'Camera + screen recordings', platforms: ['youtube', 'instagram', 'tiktok'],
  },
};
/** Display name ("Dan", "DepthMe", "James") for labels and alerts. */
export const brandName = (b: string | null | undefined) => (b === 'depthme' ? 'DepthMe' : b === 'james' ? 'James' : 'Dan');

export const isBrand = (v: unknown): v is Brand => v === 'dan' || v === 'depthme' || v === 'james';
export const brandParam = (v: string | null | undefined): Brand | null => (isBrand(v) ? v : null);
