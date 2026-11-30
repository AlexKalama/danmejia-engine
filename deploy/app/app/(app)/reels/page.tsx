import { redirect } from 'next/navigation';

export const dynamic = 'force-dynamic';

export default async function Page({ searchParams }: { searchParams: Promise<{ start?: string }> }) {
  const { start } = await searchParams;
  redirect(`/home?tab=reels${start ? `&start=${start}` : ''}`);
}
