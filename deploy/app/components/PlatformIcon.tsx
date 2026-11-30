// Platform marks for channel chips (simplified, drawn here): YouTube red play tile, Instagram gradient
// camera tile, TikTok black note tile. Used instead of writing the platform names out.
import { useId } from 'react';

export function PlatformIcon({ p, size = 20 }: { p: string; size?: number }) {
  const id = useId().replace(/:/g, '');
  if (p === 'youtube') {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" aria-label="YouTube" role="img">
        <rect x="1" y="4" width="22" height="16" rx="5" fill="#FF0033" />
        <path d="M10 8.6v6.8l5.8-3.4z" fill="#fff" />
      </svg>
    );
  }
  if (p === 'instagram') {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" aria-label="Instagram" role="img">
        <defs>
          <radialGradient id={`ig${id}`} cx="30%" cy="107%" r="150%">
            <stop offset="0" stopColor="#fdf497" />
            <stop offset=".1" stopColor="#fdf497" />
            <stop offset=".5" stopColor="#fd5949" />
            <stop offset=".68" stopColor="#d6249f" />
            <stop offset="1" stopColor="#285AEB" />
          </radialGradient>
        </defs>
        <rect x="1" y="1" width="22" height="22" rx="6.5" fill={`url(#ig${id})`} />
        <rect x="5.5" y="5.5" width="13" height="13" rx="4" fill="none" stroke="#fff" strokeWidth="1.8" />
        <circle cx="12" cy="12" r="3.1" fill="none" stroke="#fff" strokeWidth="1.8" />
        <circle cx="16.2" cy="7.8" r="1" fill="#fff" />
      </svg>
    );
  }
  if (p === 'tiktok') {
    const note = 'M13.2 4.5h2.4c.2 1.7 1.5 3 3.2 3.2v2.4c-1.2 0-2.3-.4-3.2-1v5.2a4.3 4.3 0 1 1-4.3-4.3c.2 0 .4 0 .6.1v2.5a1.9 1.9 0 1 0 1.3 1.8z';
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" aria-label="TikTok" role="img">
        <rect x="1" y="1" width="22" height="22" rx="6.5" fill="#000" stroke="#333" strokeWidth=".8" />
        <path d={note} fill="#25F4EE" transform="translate(-.7 -.5)" />
        <path d={note} fill="#FE2C55" transform="translate(.7 .5)" />
        <path d={note} fill="#fff" />
      </svg>
    );
  }
  return <span>{p}</span>;
}
