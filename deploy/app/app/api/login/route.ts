import { NextResponse } from 'next/server';
import { checkPassword, SESSION_COOKIE, SESSION_DAYS, signSession } from '@/lib/auth';

export const dynamic = 'force-dynamic';

// Small in-memory brake on guessing: 8 tries per 10 minutes per IP.
const tries = new Map<string, number[]>();

export async function POST(req: Request) {
  const ip = (req.headers.get('x-forwarded-for') || 'local').split(',')[0].trim();
  const now = Date.now();
  const recent = (tries.get(ip) || []).filter((t) => now - t < 600_000);
  if (recent.length >= 8) return NextResponse.json({ error: 'Too many tries. Wait 10 minutes.' }, { status: 429 });
  const { password } = (await req.json().catch(() => ({}))) as { password?: string };
  if (!(await checkPassword(password || ''))) {
    tries.set(ip, [...recent, now]);
    return NextResponse.json({ error: 'Wrong password' }, { status: 401 });
  }
  tries.delete(ip);
  const res = NextResponse.json({ ok: true });
  const secure = (req.headers.get('x-forwarded-proto') || new URL(req.url).protocol.replace(':', '')) === 'https';
  res.cookies.set(SESSION_COOKIE, signSession(), { httpOnly: true, sameSite: 'lax', secure, path: '/', maxAge: SESSION_DAYS * 86400 });
  return res;
}
