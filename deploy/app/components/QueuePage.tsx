'use client';
import { AppHeader } from './AppHeader';
import { QueueView } from './QueueView';
import { useReview } from './review';

/** Queue tab: what is approved, sending, scheduled, live, failed, and anything that needs attention. */
export function QueuePage() {
  const { refreshStats, brand } = useReview();
  return (
    <div className="page">
      <AppHeader title="Queue" sub="Approved → Postiz → live. Errors and QA problems first." />
      <QueueView key={brand} onChanged={refreshStats} />
    </div>
  );
}
