/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  // local test builds use NEXT_DIST_DIR (e.g. .next-local) so a `next dev` in the same folder can't wipe them
  distDir: process.env.NEXT_DIST_DIR || '.next',
  reactStrictMode: true,
  poweredByHeader: false,
  serverExternalPackages: ['pg', 'bcryptjs'],
  // slide renderer fonts + the carousel research rules Claude drafts with, shipped inside the standalone build
  outputFileTracingIncludes: {
    '/**': ['./assets/fonts/**', './assets/depthme/**', './research/CAROUSEL_STORYTELLING.md'],
  },
};
export default nextConfig;
