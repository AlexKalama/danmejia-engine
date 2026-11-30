import { brandParam } from '@/lib/brands';
import { stats } from '@/lib/pieces';

export const dynamic = 'force-dynamic';

export async function GET(req: Request) {
  return Response.json(await stats(brandParam(new URL(req.url).searchParams.get('brand'))));
}
