import { NextResponse, type NextRequest } from 'next/server';
import { SESSION_COOKIE, verifySession } from '@/lib/auth';

export const config = {
  runtime: 'nodejs',
  matcher: ['/((?!_next/|login|privacy|terms|go/|api/login|api/health|api/conversions|manifest.webmanifest|sw.js|icons/|favicon.ico).*)'],
};

export function middleware(req: NextRequest) {
  if (verifySession(req.cookies.get(SESSION_COOKIE)?.value)) return NextResponse.next();
  if (req.nextUrl.pathname.startsWith('/api/')) {
    return NextResponse.json({ error: 'not signed in' }, { status: 401 });
  }
  const url = req.nextUrl.clone();
  url.pathname = '/login';
  url.search = '';
  return NextResponse.redirect(url);
}
