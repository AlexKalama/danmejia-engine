import { createHash, createHmac, timingSafeEqual } from 'node:crypto';

// Single-user login. APP_PASSWORD_HASH is a bcrypt hash (npm run hash-password).
// The session cookie is "<expiry>.<hmac>" signed with a key derived from that hash,
// so changing the password logs every device out and no extra secret is needed.

export const SESSION_COOKIE = 'dan_session';
export const SESSION_DAYS = 30;

function key(): Buffer {
  const h = process.env.APP_PASSWORD_HASH;
  if (!h) throw new Error('APP_PASSWORD_HASH is not set');
  return createHash('sha256').update('dan-autopilot-session:' + h).digest();
}

export function signSession(now = Date.now()): string {
  const exp = Math.floor(now / 1000) + SESSION_DAYS * 86400;
  const mac = createHmac('sha256', key()).update(String(exp)).digest('base64url');
  return `${exp}.${mac}`;
}

export function verifySession(token: string | undefined | null): boolean {
  if (!token || !process.env.APP_PASSWORD_HASH) return false;
  const [expS, mac] = token.split('.');
  const exp = Number(expS);
  if (!exp || !mac || exp * 1000 < Date.now()) return false;
  const want = createHmac('sha256', key()).update(String(exp)).digest();
  let got: Buffer;
  try {
    got = Buffer.from(mac, 'base64url');
  } catch {
    return false;
  }
  return got.length === want.length && timingSafeEqual(got, want);
}

export async function checkPassword(password: string): Promise<boolean> {
  const hash = process.env.APP_PASSWORD_HASH;
  if (!hash || !password) return false;
  const bcrypt = (await import('bcryptjs')).default;
  return bcrypt.compare(password, hash);
}
