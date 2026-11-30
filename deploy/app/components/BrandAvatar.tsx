import { BRANDS, type BrandFilter } from '@/lib/brands';

/** Brand avatar: yellow D for Dan, a black-on-white DepthMe mark, both stacked for "All". */
export function BrandAvatar({ brand, size = 32, ring = false }: { brand: BrandFilter; size?: number; ring?: boolean }) {
  if (brand === 'all') {
    return (
      <span className="bav-stack" style={{ width: size * 1.35, height: size }}>
        <BrandAvatar brand="depthme" size={size * 0.78} />
        <BrandAvatar brand="dan" size={size * 0.78} />
      </span>
    );
  }
  return (
    <span className={`bav ${brand} ${ring ? 'ring' : ''}`} style={{ width: size, height: size, fontSize: size * (brand === 'dan' ? 0.46 : 0.36) }}>
      {BRANDS[brand].initial}
    </span>
  );
}
