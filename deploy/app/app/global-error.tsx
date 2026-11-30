'use client';

// Last-resort screen: offer a reload instead of a blank "application error".
export default function GlobalError({ reset }: { error: Error; reset: () => void }) {
  return (
    <html lang="en">
      <body style={{ background: '#000', color: '#f5f5f5', fontFamily: 'system-ui', display: 'grid', placeItems: 'center', minHeight: '100dvh', margin: 0 }}>
        <div style={{ textAlign: 'center', padding: 24 }}>
          <p style={{ fontSize: 18, fontWeight: 700 }}>Something went wrong.</p>
          <button onClick={() => (typeof window !== 'undefined' ? window.location.reload() : reset())} style={{ marginTop: 12, minHeight: 48, padding: '0 22px', borderRadius: 12, border: 0, background: '#FFD400', color: '#000', fontWeight: 800, fontSize: 15 }}>
            Reload the app
          </button>
        </div>
      </body>
    </html>
  );
}
